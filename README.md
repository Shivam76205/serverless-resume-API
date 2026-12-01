# Serverless Resume API on AWS

AWS SAM project for a protected resume REST API using API Gateway, Python Lambda, and DynamoDB. Routes: GET /personal, /experience, /education, /skills, /resume. All routes require an API key.

## Deploy

Requirements: AWS CLI v2, SAM CLI, Python 3.12, and a configured AWS identity with deployment permissions.

Edit src/resume.json, then run:

```sh
sam build
sam deploy --guided
```

The stack creates a DynamoDB table (PK/SK), API Gateway REST API, Lambda reader, seed custom resource, API key, and usage plan (2 requests/second, burst 5, 1,000/day). Limits are best-effort. The API is public to anyone with the key; do not include sensitive data.

Find ApiUrl and ApiKeyId in CloudFormation outputs. Retrieve the key value with `aws apigateway get-api-key --api-key YOUR_API_KEY_ID --include-value --query value --output text`. Keep it private.

```sh
curl -H 'x-api-key: YOUR_API_KEY' https://YOUR_API_ID.execute-api.YOUR_REGION.amazonaws.com/prod/personal
```

## Local check and removal

```sh
python -m unittest discover -s tests -v
sam local invoke ResumeFunction --event events/personal.json
sam delete --stack-name YOUR_STACK_NAME
```

The tests use a mock table. Deleting the stack removes the table and data.

## Push to GitHub

Create a new empty repository, extract this ZIP, and open a terminal in `serverless-resume-api`:

```sh
git init
git add .
git commit -m "Build serverless resume API"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the URL. Authenticate with `gh auth login` or use SSH. Never commit AWS credentials or API keys.

Files: template.yaml (infrastructure), src/app.py (API), src/seed.py (DynamoDB seed), src/resume.json (sample data), tests/ (unit tests), events/ (sample event).
