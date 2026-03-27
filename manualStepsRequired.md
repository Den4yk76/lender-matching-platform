# Manual Steps Required

These are steps that need to be done manually after the automated build is complete.

## 1. Create GitHub Repository

```bash
cd lender-matching-platform
git init
git add -A
git commit -m "Lender matching platform - initial implementation"
```

Then create a new repo on GitHub and push:
```bash
git remote add origin https://github.com/YOUR_USERNAME/lender-matching-platform.git
git branch -M main
git push -u origin main
```

## 2. Verify Local Setup Works

Terminal 1 (backend):
```bash
cd backend
source .venv/bin/activate
rm -f lender_matching.db    # fresh DB
uvicorn app.main:app --reload --port 8000
```

Terminal 2 (frontend):
```bash
cd frontend
npm run dev
```

Open http://localhost:5173 in browser. Walk through:
1. Create a new loan application (fill out the form)
2. Submit and see matching results
3. Check the Lender Policies page
4. Try editing a tier's criteria

## 3. Record Video Presentation

The assignment requires "a video presentation showcasing what you built and explaining the code."

Suggested structure (5-10 minutes):
1. **Demo walkthrough** (3-4 min):
   - Show the dashboard
   - Create a loan application (walk through the form steps)
   - Show matching results with pass/fail detail per lender
   - Show the lender policies page (view and edit a policy)
   - Show a second application with different characteristics to demonstrate different matching outcomes

2. **Architecture overview** (2-3 min):
   - Show the project structure
   - Explain the Lender > Program > Tier data model
   - Walk through the matching engine flow (global restrictions → program gates → tier evaluation)
   - Show the rule evaluator pattern (pick one evaluator as example)
   - Show the seed data and how lender policies are structured

3. **Design decisions** (1-2 min):
   - Why hybrid schema (relational + JSON criteria)
   - Why strategy pattern for rules (extensibility)
   - What you'd add with more time

Tools for recording: QuickTime (macOS built-in), Loom, or OBS Studio.

## 4. Docker Setup (Optional)

If you want to demo with PostgreSQL instead of SQLite:

1. Install Docker Desktop: https://www.docker.com/products/docker-desktop/
2. Run: `docker-compose up --build`
3. Access frontend at http://localhost:5173

## 5. Final Review Checklist

Before submitting:
- [ ] GitHub repo is public (or shared with reviewer)
- [ ] README.md has setup instructions
- [ ] DECISIONS.md documents design choices
- [ ] `npm run build` succeeds with no errors
- [ ] `python -m pytest tests/ -v` passes all tests
- [ ] Video is recorded and linked/uploaded
- [ ] Application can be created through the UI
- [ ] Matching produces correct results for different scenarios
- [ ] Lender policies can be viewed and edited
