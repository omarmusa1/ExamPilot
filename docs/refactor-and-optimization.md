# Refactor and Optimization Report

## Scope

The refactor extracted submission grading from `take_quiz()` and split AI JSON parsing and
demo question construction into focused functions. The behavior was preserved and covered by
the existing full-student-flow tests.

## Before / after metrics

| Metric | Before | After | Result |
|--------|--------|-------|--------|
| Test suite | 3 failures, 9 passes, 8 teardown errors | 16 passes | Fixed test and database lifecycle issues |
| Coverage | 55% (before the new tests) | 66% | Above the 60% target |
| `take_quiz` cyclomatic complexity | 15 | 8 | Reduced by extracting grading |
| `parse_ai_json` complexity | 16 | 8 | Split type-specific parsing |
| `_generate_demo` complexity | 12 | 8 | Split question builders |
| Ruff lint issues | 4 (3 C901, 1 E741) | 0 | Clean |
| Demo generation, 100 runs | 98.71 ms | 61.44 ms | 37.7% faster |

The latency measurement runs `ai.generate_questions(LESSON, 4)` 100 times in demo mode on the
same machine. It is a local benchmark, not a production guarantee.

## Refactor details

- `grade_submission()` now owns form collection and grading.
- `_parse_use_case()`, `_parse_true_false()` and `_parse_mcq()` isolate validation.
- `_make_use_case()`, `_make_true_false()` and `_make_mcq()` isolate demo question creation.
- `db.get_conn()` now closes SQLite connections after commit or rollback.
- The result template uses the `pts` filter so integer scores display consistently.

## Review checklist

- Human review required for AI-generated refactors.
- Tests and Ruff run through GitHub Actions.
- No behavior change to question storage or grading semantics.
- Provider calls remain optional and demo fallback remains available.
