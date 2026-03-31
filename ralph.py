#!/usr/bin/env python3
"""
Ralph Lab — autonomous loop runner for local Ollama and cloud (Sonnet) model evaluation.
Usage: python ralph.py <task_dir> --model <ollama_model> [--max-iter 10]
       python ralph.py <task_dir> --model claude-sonnet-4-6 [--max-iter 10]
Prints the run directory path to stdout on completion.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import requests

SYSTEM_PROMPT = """You are an autonomous agent completing tasks. You MUST follow these rules EXACTLY:

RULE 1 — OUTPUT FILES USING THIS EXACT FORMAT (no exceptions):
<file name="hello.py">
# your code here
</file>

Do NOT use markdown code fences (```python). Use ONLY the <file name="..."> format above.
You may output multiple files in one response.

RULE 2 — SIGNAL COMPLETION:
After outputting ALL required files, write TASK_COMPLETE on its own line.

RULE 3 — BE COMPLETE:
Write the full, working solution. Do not explain at length — just output the files.

EXAMPLE CORRECT RESPONSE:
<file name="hello.py">
print("Hello, World!")
</file>
TASK_COMPLETE

Current working files will be shown to you each iteration. Do not repeat files that are already correct."""

OLLAMA_URL = "http://localhost:11434/api/generate"

# Cloud model prefix — any model starting with "claude-" routes to Anthropic API
CLOUD_MODEL_PREFIXES = ("claude-",)

# OpenAI-compatible inference providers — prefix → base URL
OPENAI_COMPAT_ROUTES = {
    "fireworks": "https://api.fireworks.ai/inference/v1",
    "together":  "https://api.together.xyz/v1",
    "groq":      "https://api.groq.com/openai/v1",
}

# CLOUD_MODEL_ALIASES is intentionally EMPTY in ralph.py.
#
# ralph.py is a dumb executor — it calls exactly the model string it receives.
# Strategy routing (including cloud offload decisions) happens in run_strategy.py,
# which passes the fully-resolved model string (e.g. "fireworks/accounts/...").
#
# This separation is critical for experiment integrity:
#   local-single, local-routed → always pass Ollama model names → always hit Ollama
#   hybrid-routed              → run_strategy.py resolves to "fireworks/..." or "claude-..."
#   cloud-only                 → run_strategy.py passes "claude-sonnet-4-6"
#
# DO NOT add aliases here — it silently corrupts local-* strategies.
CLOUD_MODEL_ALIASES: dict[str, str] = {}

# Provider-aware cost rates (USD per million tokens)
PROVIDER_RATES: dict[str, dict] = {
    "fireworks": {"input": 0.20,  "output": 0.20},   # 4–16B tier
    "together":  {"input": 0.10,  "output": 0.30},   # Mistral Small tier (~$0.10/$0.30); DR1 is $3/$7
    "groq":      {"input": 0.05,  "output": 0.08},   # Llama 3.1 8B
    "claude":    {"input": 3.00,  "output": 15.00},  # Sonnet
    "ollama":    {"input": 0.00,  "output": 0.00},   # local — zero marginal cost
    "sonnet-sim":{"input": 3.00,  "output": 15.00},  # simulated Sonnet rate for local
}

COMPLETION_SIGNALS = ["TASK_COMPLETE", "<done>", "exit 0"]


def _get_anthropic_key() -> str:
    """Retrieve Anthropic API key from environment or 1Password."""
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if key:
        return key
    try:
        result = subprocess.run(
            ["op", "read", "op://OpenClaw/Anthropic API Key/notesPlain"],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    raise RuntimeError("Could not retrieve Anthropic API key. Set ANTHROPIC_API_KEY or configure 1Password.")


def _get_cloud_key(provider: str) -> str:
    """Retrieve API key for an inference provider from env or 1Password."""
    env_vars = {
        "fireworks": "FIREWORKS_API_KEY",
        "together":  "TOGETHER_API_KEY",
        "groq":      "GROQ_API_KEY",
    }
    op_items = {
        "fireworks": "Fireworks.ai API Credentials",
        "together":  "Together.ai API Credentials",
        "groq":      "Groq API Credentials",
    }
    key = os.environ.get(env_vars.get(provider, ""), "")
    if key:
        return key
    item = op_items.get(provider)
    if item:
        try:
            result = subprocess.run(
                ["op", "item", "get", item, "--vault", "OpenClaw",
                 "--fields", "label=credential", "--reveal"],
                capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass
    raise RuntimeError(f"Could not retrieve API key for provider: {provider}. "
                       f"Set {env_vars.get(provider, 'API_KEY')} or configure 1Password.")


def call_openai_compat(model_string: str, prompt: str) -> dict:
    """Call an OpenAI-compatible inference provider (Fireworks, Together, Groq).

    model_string format: "<provider>/<actual_model_id>"
    e.g. "fireworks/accounts/fireworks/models/deepseek-r1-distill-llama-8b"
    """
    import openai as _openai

    provider = model_string.split("/")[0]
    base_url = OPENAI_COMPAT_ROUTES.get(provider)
    if not base_url:
        raise ValueError(f"Unknown cloud provider prefix: '{provider}'. "
                         f"Known: {list(OPENAI_COMPAT_ROUTES)}")

    actual_model = model_string[len(provider) + 1:]

    t_start = time.time()
    try:
        api_key = _get_cloud_key(provider)
        client = _openai.OpenAI(api_key=api_key, base_url=base_url)

        # Split system/user at the "---" separator (ralph.py prompt convention)
        parts = prompt.split("\n\n---\n\n", 1)
        system_text = parts[0] if len(parts) > 1 else SYSTEM_PROMPT
        user_text   = parts[1] if len(parts) > 1 else prompt

        response = client.chat.completions.create(
            model=actual_model,
            messages=[
                {"role": "system", "content": system_text},
                {"role": "user",   "content": user_text},
            ],
            max_tokens=4096,
            temperature=0.7,
        )

        elapsed_ms   = int((time.time() - t_start) * 1000)
        response_text = response.choices[0].message.content if response.choices else ""
        tokens_in    = response.usage.prompt_tokens     if response.usage else 0
        tokens_out   = response.usage.completion_tokens if response.usage else 0

        return {
            "response":         response_text,
            "tokens_in":        tokens_in,
            "tokens_out":       tokens_out,
            "response_time_ms": elapsed_ms,
        }
    except Exception as e:
        elapsed_ms = int((time.time() - t_start) * 1000)
        return {"response": f"[ERROR: {e}]", "tokens_in": 0, "tokens_out": 0,
                "response_time_ms": elapsed_ms}


def call_anthropic(model: str, prompt: str) -> dict:
    """Call Anthropic API (Sonnet) and return response with timing/token metadata."""
    import anthropic as _anthropic

    t_start = time.time()
    try:
        api_key = _get_anthropic_key()
        client = _anthropic.Anthropic(api_key=api_key)

        # Combine system prompt + task prompt into messages (Anthropic API style)
        # Split at the first --- separator — everything before is system, after is user
        parts = prompt.split("\n\n---\n\n", 1)
        system_text = parts[0] if len(parts) > 1 else SYSTEM_PROMPT
        user_text = parts[1] if len(parts) > 1 else prompt

        response = client.messages.create(
            model=model,
            max_tokens=4096,
            system=system_text,
            messages=[{"role": "user", "content": user_text}],
        )

        elapsed_ms = int((time.time() - t_start) * 1000)
        response_text = response.content[0].text if response.content else ""
        tokens_in = response.usage.input_tokens if response.usage else 0
        tokens_out = response.usage.output_tokens if response.usage else 0

        return {
            "response": response_text,
            "tokens_in": tokens_in,
            "tokens_out": tokens_out,
            "response_time_ms": elapsed_ms,
        }
    except Exception as e:
        elapsed_ms = int((time.time() - t_start) * 1000)
        return {"response": f"[ERROR: {e}]", "tokens_in": 0, "tokens_out": 0, "response_time_ms": elapsed_ms}


def parse_files_from_response(response: str) -> dict[str, str]:
    """Extract <file ...>...</file> blocks from model response.
    
    Supports multiple formats:
      <file name="foo.py">...</file>
      <file name='foo.py'>...</file>
      <file foo.py>...</file>
    """
    files = {}
    # Format 1: <file name="foo.py"> or <file name='foo.py'>
    pattern1 = re.compile(r'<file\s+name=["\']([^"\']+)["\']>(.*?)</file>', re.DOTALL)
    for match in pattern1.finditer(response):
        filename = match.group(1).strip()
        content = match.group(2)
        if content.startswith('\n'):
            content = content[1:]
        files[filename] = content

    # Format 2: <file foo.py> (no quotes, no name= attribute)
    pattern2 = re.compile(r'<file\s+([\w\-./]+\.\w+)>(.*?)</file>', re.DOTALL)
    for match in pattern2.finditer(response):
        filename = match.group(1).strip()
        content = match.group(2)
        if content.startswith('\n'):
            content = content[1:]
        if filename not in files:  # Don't overwrite format1 matches
            files[filename] = content

    # Format 3: fallback — markdown code fence with filename hint
    # Matches: ```python\n# filename: foo.py\n...``` or ```\n# foo.py\n...```
    if not files:
        fence_pattern = re.compile(
            r'```(?:python|bash|json|yaml|sh|)?\n(?:#\s*(?:filename?|file):\s*([\w\-./]+\.\w+)\n)?(.*?)```',
            re.DOTALL | re.IGNORECASE
        )
        # Also try to infer filename from task context
        inferred_names = ["hello.py", "fizzbuzz.py", "parser.py", "solution.py", "main.py"]
        fence_idx = 0
        for match in fence_pattern.finditer(response):
            fname = match.group(1)
            content = match.group(2)
            if not fname:
                fname = inferred_names[fence_idx] if fence_idx < len(inferred_names) else f"file_{fence_idx}.py"
            if content.strip():
                files[fname] = content
                fence_idx += 1

    return files


def check_completion(response: str, run_dir: Path) -> bool:
    """Check if the model has signalled task completion."""
    for signal in COMPLETION_SIGNALS:
        if signal in response:
            return True
    # Check for DONE file
    if (run_dir / "DONE").exists():
        return True
    return False


def build_prompt(task_dir: Path, run_dir: Path, iteration: int) -> str:
    """Build the prompt for this iteration."""
    prompt_path = task_dir / "PROMPT.md"
    task_prompt = prompt_path.read_text()

    parts = [SYSTEM_PROMPT, "\n\n---\n\n", task_prompt]

    # Add current working files
    working_files = []
    if run_dir.exists():
        for f in sorted(run_dir.iterdir()):
            if f.is_file() and f.name != "run.log" and not f.name.startswith("."):
                try:
                    content = f.read_text()
                    working_files.append(f"### {f.name}\n```\n{content}\n```")
                except Exception:
                    pass

    if working_files:
        parts.append(f"\n\n---\n\n## Current Working Files (Iteration {iteration})\n\n")
        parts.append("\n\n".join(working_files))
    else:
        parts.append(f"\n\n---\n\n## Current Working Files (Iteration {iteration})\n\nNo files yet.")

    return "".join(parts)


def call_model(model: str, prompt: str) -> dict:
    """Dispatch to the correct backend based on model name.

    Resolution order:
    1. CLOUD_MODEL_ALIASES — local Ollama name → cloud model string
    2. CLOUD_MODEL_PREFIXES — "claude-*" → Anthropic API
    3. OPENAI_COMPAT_ROUTES — "fireworks/*", "together/*", "groq/*" → provider
    4. Default → Ollama

    Returns a dict with keys:
      response         - the model's text output
      tokens_in        - prompt/input token count
      tokens_out       - output token count
      response_time_ms - wall-clock ms for the full request
    """
    # Anthropic (claude-*)
    if any(model.startswith(p) for p in CLOUD_MODEL_PREFIXES):
        return call_anthropic(model, prompt)

    # OpenAI-compatible providers (fireworks/*, together/*, groq/*)
    for provider in OPENAI_COMPAT_ROUTES:
        if model.startswith(provider + "/"):
            return call_openai_compat(model, prompt)

    # Default: Ollama
    return _call_ollama(model, prompt)


def _call_ollama(model: str, prompt: str) -> dict:
    """Call Ollama REST API and return response with timing/token metadata.

    qwen3-family models tend to spend their budget in thinking mode and may
    return an empty `response`. We explicitly disable thinking for the eval loop
    so file output lands in the actual response channel.
    """
    actual_prompt = prompt
    if model.startswith("qwen3"):
        actual_prompt = "/no_think\n" + prompt

    t_start = time.time()
    try:
        resp = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": actual_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 4096,
                    "num_ctx": 8192,
                },
            },
            timeout=600,
        )
        resp.raise_for_status()
        data = resp.json()

        response_text = data.get("response", "")
        thinking = data.get("thinking", "")

        # For qwen3/thinking models: if response is empty but thinking has content,
        # the model may have used all tokens on CoT. Return thinking content as fallback
        # so we can at least parse any file blocks it produced.
        if not response_text.strip() and thinking:
            response_text = thinking

        elapsed_ms = int((time.time() - t_start) * 1000)

        return {
            "response": response_text,
            "tokens_in": data.get("prompt_eval_count", 0),
            "tokens_out": data.get("eval_count", 0),
            "response_time_ms": elapsed_ms,
        }
    except requests.exceptions.Timeout:
        elapsed_ms = int((time.time() - t_start) * 1000)
        return {"response": "[ERROR: Ollama request timed out]", "tokens_in": 0, "tokens_out": 0, "response_time_ms": elapsed_ms}
    except Exception as e:
        elapsed_ms = int((time.time() - t_start) * 1000)
        return {"response": f"[ERROR: {e}]", "tokens_in": 0, "tokens_out": 0, "response_time_ms": elapsed_ms}


def run_ralph(task_dir: str, model: str, max_iter: int = 10, strategy: str = "local-routed") -> Path:
    """Run the ralph loop. Returns the run directory path."""
    task_path = Path(task_dir).resolve()
    task_name = task_path.name

    # Sanitize model name for filesystem
    model_slug = model.replace(":", "_").replace("/", "_")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    run_dir = Path.home() / "projects" / "ralph-lab" / "runs" / task_name / model_slug / timestamp
    run_dir.mkdir(parents=True, exist_ok=True)

    log_path = run_dir / "run.log"

    def log(msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        print(line, file=sys.stderr)
        with open(log_path, "a") as f:
            f.write(line + "\n")

    log(f"Starting ralph loop: task={task_name}, model={model}, max_iter={max_iter}")
    log(f"Run dir: {run_dir}")

    completed = False
    iterations_done = 0
    total_tokens_in = 0
    total_tokens_out = 0
    total_response_time_ms = 0

    for iteration in range(1, max_iter + 1):
        log(f"\n=== Iteration {iteration}/{max_iter} ===")
        iterations_done = iteration

        prompt = build_prompt(task_path, run_dir, iteration)
        log(f"Sending prompt ({len(prompt)} chars) to {model}...")

        call_result = call_model(model, prompt)
        response = call_result["response"]
        iter_tokens_in = call_result["tokens_in"]
        iter_tokens_out = call_result["tokens_out"]
        iter_time_ms = call_result["response_time_ms"]

        total_tokens_in += iter_tokens_in
        total_tokens_out += iter_tokens_out
        total_response_time_ms += iter_time_ms

        log(f"Got response ({len(response)} chars) in {iter_time_ms}ms | tokens in={iter_tokens_in} out={iter_tokens_out}")

        # Log response
        with open(log_path, "a") as f:
            f.write(f"\n--- RESPONSE (iter {iteration}) ---\n{response}\n--- END RESPONSE ---\n\n")

        # Parse and write files
        new_files = parse_files_from_response(response)
        for filename, content in new_files.items():
            # Safety: don't allow path traversal
            safe_name = Path(filename).name
            file_path = run_dir / safe_name
            file_path.write_text(content)
            log(f"Wrote file: {safe_name} ({len(content)} chars)")

        # Check completion
        if check_completion(response, run_dir):
            completed = True
            log(f"Task COMPLETED after {iteration} iteration(s)!")
            break

        if iteration < max_iter:
            log("Task not complete yet, continuing...")
            time.sleep(1)  # Brief pause between iterations

    if not completed:
        log(f"Max iterations ({max_iter}) reached without completion signal.")

    # Write metadata
    task_type_file = task_path / "TASK_TYPE"
    task_type = task_type_file.read_text().strip() if task_type_file.exists() else "code"

    # Determine provider for cost calculation (model string is already fully resolved)
    if any(model.startswith(p) for p in CLOUD_MODEL_PREFIXES):
        _provider = "claude"
    elif model.startswith("fireworks/"):
        _provider = "fireworks"
    elif model.startswith("together/"):
        _provider = "together"
    elif model.startswith("groq/"):
        _provider = "groq"
    else:
        _provider = "ollama"

    rates = PROVIDER_RATES.get(_provider, PROVIDER_RATES["sonnet-sim"])
    actual_cost_usd = (
        (total_tokens_in  / 1_000_000 * rates["input"]) +
        (total_tokens_out / 1_000_000 * rates["output"])
    )
    # Also keep a simulated Sonnet-rate cost for apples-to-apples comparison
    sonnet_rates = PROVIDER_RATES["sonnet-sim"]
    simulated_cost_usd = (
        (total_tokens_in  / 1_000_000 * sonnet_rates["input"]) +
        (total_tokens_out / 1_000_000 * sonnet_rates["output"])
    )

    meta = {
        "task": task_name,
        "task_type": task_type,
        "model": model,
        "iterations": iterations_done,
        "completed": completed,
        "run_dir": str(run_dir),
        "timestamp": timestamp,
        # Wave 4 metrics
        "response_time_ms": total_response_time_ms,
        "tokens_in": total_tokens_in,
        "tokens_out": total_tokens_out,
        "simulated_cost_usd": round(simulated_cost_usd, 6),   # Sonnet-rate for comparison
        "actual_cost_usd":    round(actual_cost_usd, 6),       # real provider rate
        "provider":           _provider,
        "strategy": strategy,
    }
    log(f"Metrics: time={total_response_time_ms}ms | tokens in={total_tokens_in} out={total_tokens_out} | simulated_cost=${simulated_cost_usd:.6f}")
    (run_dir / "meta.json").write_text(json.dumps(meta, indent=2))
    log(f"Metadata written to meta.json")
    log(f"Run complete. Run dir: {run_dir}")

    # Print run_dir to stdout for capture by run.sh
    print(str(run_dir))
    return run_dir


def main():
    parser = argparse.ArgumentParser(description="Ralph Lab — autonomous loop runner")
    parser.add_argument("task_dir", help="Path to task directory (containing PROMPT.md)")
    parser.add_argument("--model", required=True, help="Ollama model name")
    parser.add_argument("--max-iter", type=int, default=10, help="Max iterations (default: 10)")
    parser.add_argument("--strategy", default="local-routed",
                        help="Strategy label: cloud-only|local-single|local-routed|hybrid-routed (default: local-routed)")
    args = parser.parse_args()

    run_ralph(args.task_dir, args.model, args.max_iter, args.strategy)


if __name__ == "__main__":
    main()
