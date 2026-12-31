# Dataset Isolation Audit

- TEST A: `data/team_test/test_a_team.csv`
- TEST B: `organizer/private_data/test_b_private.csv`
- TEST B was not opened, parsed, or loaded by the experimental stages.
- No experimental script received TEST B as an input.
- No generated participant package contains TEST B or the complete official test file.
- The private file remained unchanged in its coordinator-only location.
- Final TEST B evaluation is documented in `scripts/final_evaluate.py` and is not executed here.
