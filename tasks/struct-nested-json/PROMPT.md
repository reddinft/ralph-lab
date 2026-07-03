# Task: Deeply Nested JSON Generation

Convert the following company description into a well-structured, deeply nested JSON object. Write the output to `output.json`.

## Company Description

**TechCorp** is a technology company:
- Founded: 2010
- Total employees: 500
- Headquarters: San Francisco

### Departments

#### Engineering (150 people)
- VP: Sarah Chen
- Sub-teams:
  - **Backend** — 45 people, lead: Mike Johnson
    - Projects: API Gateway (active), Auth Service (active), Data Pipeline (on-hold)
  - **Frontend** — 40 people, lead: Lisa Park
    - Projects: Design System (active), Mobile App (active), Dashboard v2 (planning)
  - **DevOps** — 35 people, lead: Tom Wilson
    - Projects: CI/CD Migration (active), K8s Upgrade (active), Monitoring Stack (completed)

#### Product (80 people)
- VP: James Lee
- Sub-teams:
  - **UX** — 20 people, lead: Anna Morris
  - **Product Management** — 30 people, lead: David Chang
  - **Analytics** — 30 people, lead: Rachel Torres

#### Sales (120 people)
- VP: Robert Kim
- Regions:
  - **North America** — revenue: $5,200,000
  - **Europe** — revenue: $3,100,000
  - **Asia-Pacific** — revenue: $1,800,000

## Requirements
- Use `snake_case` for all JSON keys
- Nest the data logically (departments → sub-teams → projects)
- Use arrays for collections (departments, sub_teams, projects, regions)
- Include all numeric values as numbers (not strings)
- Revenue values should be plain numbers (e.g. `5200000`)
- Each project should have at minimum `name` and `status` fields
- The output must be valid, parseable JSON

Write the complete nested JSON to `output.json`.

Output TASK_COMPLETE when done.
