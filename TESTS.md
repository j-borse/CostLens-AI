# Verification guide

## Running the suite

From backend with the virtual environment active, run `python -m pytest -q`. Use `python -m pytest -v` for individual names or `python -m pytest tests/test_reports.py::test_public_png -q` for one test. Run `python -m pip check` separately. From the repository root run `npm --prefix frontend run lint` and `npm --prefix frontend run build`. The build runs the TypeScript check before Vite.

The standard local run passed 136 tests and skipped four PostgreSQL tests. A separate run of revision 098ab9b against a disposable local PostgreSQL instance passed 140 tests with two warnings. Use a direct COSTLENS_TEST_DATABASE_URL to a disposable database only. The fixture creates and drops schemas. See [database instructions](backend/POSTGRES.md).

## Verification on 21 December 2026

At revision `7885469`, all 140 backend cases passed with two warnings against disposable PostgreSQL. Both GitHub Actions jobs passed. The live manual comparison returned HTTP 200 for the catalog and comparison, with $864.83 monthly savings and $10,377.94 annual savings. A separate browser check used the deployed bundle with a simulated 502 followed by a successful catalog response. The review form opened after two requests. This retry check ran separately from pytest.

## Browser checks

On 2026-12-20 a Chromium session loaded the live Vercel site, selected manual input, fetched models and submitted the README example to Render. Both requests returned 200. Monthly savings displayed $864.83. Annual and monthly controls were exercised and the results view fit a 390 px viewport. This path uses no Gemini or email request.

The [mobile Lighthouse report](docs/lighthouse.html) covers the deployed homepage in one simulated run with Lighthouse 12.8.2. Performance 92, accessibility 100 and best practices 100 cleared the brief’s 85/90/90 thresholds. The runner warned about a slow CPU. Network latency, cold starts and later builds can change results. The audit used a proxy with certificate checks bypassed in the runner, so verify TLS separately. Repeat with Chrome DevTools Lighthouse in Mobile mode.

## Regression checks before release

- Refresh a partially completed draft in the same tab, resume it, clear it and refresh again.
- Add another workload with half the example volume. Check $1,350 baseline and $1,297.24 monthly savings. Remove it and recheck $900.
- Verify the fallback when a key is absent. HTTP 200 alone does not prove that the returned workload is complete.
- Publish only synthetic data. Check the public page and card in a private window and confirm the name and contact fields are absent. Verify the link after a restart.
- Test transactional delivery only to a consenting address. Provider acceptance and inbox delivery are separate checks.

## Automated test inventory

There are 138 test functions and 140 cases. The threshold test runs separately for intake, optimize and calculate. Each heading is relative to backend. Each entry names the test and the behavior it checks.

### tests/test_ai_budget.py

- `test_initial_budget` — initial budget.
- `test_budget_reservation` — budget reservation.
- `test_unused_reservation_released` — unused reservation released.
- `test_budget_limit_enforced` — budget limit enforced.
- `test_failed_request_keeps_reservation` — failed request keeps reservation.
- `test_budget_persists_after_restart` — budget persists after restart.
- `test_rolling_daily_window` — rolling daily window.
- `test_maximum_budget_cannot_exceed_five` — maximum budget cannot exceed five.
- `test_reservation_cannot_be_settled_twice` — reservation cannot be settled twice.
- `test_concurrent_requests_respect_limit` — concurrent requests respect limit.

### tests/test_combined_optimizer.py

- `test_baseline_cost_preserved` — baseline cost preserved.
- `test_best_option_has_lowest_cost` — best option has lowest cost.
- `test_optimization_reduces_cost` — optimization reduces cost.
- `test_returns_maximum_three_options` — returns maximum three options.
- `test_combined_no_double_counting` — combined no double counting.
- `test_savings_equal_cost_difference` — savings equal cost difference.
- `test_annual_savings` — annual savings.
- `test_multiple_workload_optimization` — multiple workload optimization.
- `test_meterline_is_hypothetical` — meterline is hypothetical.
- `test_meterline_not_double_counted` — meterline not double counted.
- `test_model_switch_and_routing_not_combined` — model switch and routing not combined.
- `test_best_option_never_worse_than_current` — best option never worse than current.

### tests/test_cost_engine.py

- `test_baseline_input_cost` — baseline input cost.
- `test_baseline_output_cost` — baseline output cost.
- `test_baseline_monthly_cost` — baseline monthly cost.
- `test_baseline_annual_cost` — baseline annual cost.
- `test_multiple_workloads` — multiple workloads.
- `test_invalid_model` — invalid model.
- `test_provider_mismatch` — provider mismatch.
- `test_invalid_request_count` — invalid request count.
- `test_invalid_cache_percentage` — invalid cache percentage.

### tests/test_discount_engine.py

- `test_discount_catalog_coverage` — discount catalog coverage.
- `test_batch_savings` — batch savings.
- `test_cache_savings` — cache savings.
- `test_combined_savings` — combined savings.
- `test_no_double_counting` — no double counting.
- `test_batch_only` — batch only.
- `test_prefix_below_cache_threshold` — prefix below cache threshold.
- `test_cache_write_cost_can_remove_savings` — cache write cost can remove savings.
- `test_invalid_cache_hit_rate` — invalid cache hit rate.
- `test_no_eligible_discounts` — no eligible discounts.
- `test_unsupported_discounts` — unsupported discounts.

### tests/test_discounts.py

- `test_discount_catalog_loads` — discount catalog loads.
- `test_unknown_model_has_no_discount` — unknown model has no discount.
- `test_meterline_discount` — meterline discount.
- `test_meterline_is_hypothetical` — meterline is hypothetical.
- `test_invalid_batch_percentage` — invalid batch percentage.
- `test_negative_cache_price` — negative cache price.
- `test_cache_batch_stacking_disabled` — cache batch stacking disabled.

### tests/test_guard_store.py

- `test_no_render_sqlite_fallback` — no render sqlite fallback.
- `test_unavailable_postgres` — unavailable postgres.
- `test_no_outbound_request_if_storage_fails` — no outbound request if storage fails.
- `test_render_link_origin` — render link origin.
- `test_forwarded_client_only_when_configured` — forwarded client only when configured.
- `test_local_unresolved_reservation_survives_expiry` — local unresolved reservation survives expiry.
- `test_pg_atomic_budget` — PostgreSQL atomic budget.
- `test_pg_daily_rollover` — PostgreSQL daily rollover.
- `test_pg_rate_concurrency_and_expiry` — PostgreSQL rate concurrency and expiry.
- `test_pg_report_roundtrip` — PostgreSQL report roundtrip.

### tests/test_health.py

- `test_health_check` — health check.
- `test_root_endpoint` — root endpoint.
- `test_invalid_endpoint` — invalid endpoint.

### tests/test_intake_api.py

- `test_intake_success` — intake success.
- `test_intake_inferred_fields` — intake inferred fields.
- `test_intake_missing_fields` — intake missing fields.
- `test_intake_budget_fallback` — intake budget fallback.
- `test_intake_gemini_failure` — intake gemini failure.
- `test_intake_empty_extraction` — intake empty extraction.
- `test_intake_storage_failure` — intake storage failure.
- `test_intake_short_description` — intake short description.
- `test_intake_whitespace_description` — intake whitespace description.
- `test_intake_description_too_long` — intake description too long.

### tests/test_intake_validator.py

- `test_valid_ai_output` — valid AI output.
- `test_missing_workload_information` — missing workload information.
- `test_negative_request_count` — negative request count.
- `test_invalid_cache_percentage` — invalid cache percentage.
- `test_unknown_ai_generated_model` — unknown AI generated model.
- `test_provider_model_mismatch` — provider model mismatch.
- `test_inferred_fields_are_preserved` — inferred fields are preserved.
- `test_empty_ai_extraction` — empty AI extraction.

### tests/test_models.py

- `test_list_models` — list models.
- `test_list_providers` — list providers.
- `test_filter_models_by_provider` — filter models by provider.
- `test_get_model_details` — get model details.
- `test_invalid_model` — invalid model.

### tests/test_optimization_api.py

- `test_calculate_cost_api` — calculate cost API.
- `test_calculate_multiple_workloads` — calculate multiple workloads.
- `test_calculate_unknown_model` — calculate unknown model.
- `test_calculate_invalid_workload` — calculate invalid workload.
- `test_calculate_empty_workloads` — calculate empty workloads.

### tests/test_optimize_api.py

- `test_optimize_api_success` — optimize API success.
- `test_optimize_api_baseline_cost` — optimize API baseline cost.
- `test_optimize_api_positive_savings` — optimize API positive savings.
- `test_optimize_multiple_workloads` — optimize multiple workloads.
- `test_optimize_top_three_options` — optimize top three options.
- `test_optimize_meterline_is_hypothetical` — optimize meterline is hypothetical.
- `test_optimize_unknown_model` — optimize unknown model.
- `test_optimize_invalid_workload` — optimize invalid workload.
- `test_optimize_empty_workloads` — optimize empty workloads.
- `test_optimize_api_no_double_counting` — optimize API no double counting.

### tests/test_quality.py

- `test_frontier_requirement` — frontier requirement.
- `test_balanced_requirement` — balanced requirement.
- `test_frontier_model_eligible` — frontier model eligible.
- `test_small_model_rejected_for_frontier` — small model rejected for frontier.
- `test_small_model_classification` — small model classification.
- `test_unknown_model_has_no_quality_evidence` — unknown model has no quality evidence.
- `test_all_models_have_quality_tiers` — all models have quality tiers.

### tests/test_rate_limit.py

- `test_threshold` — threshold.
- `test_independent_clients_and_endpoints` — independent clients and endpoints.
- `test_rolling_window` — rolling window.
- `test_concurrent_admission` — concurrent admission.
- `test_actual_app_429_and_cors` — actual app 429 and cors.
- `test_preflight_does_not_spend_quota` — preflight does not spend quota.
- `test_storage_error_fails_closed` — storage error fails closed.

### tests/test_recommendations.py

- `test_returns_top_three_models` — returns top three models.
- `test_options_sorted_by_cost` — options sorted by cost.
- `test_respects_quality_requirement` — respects quality requirement.
- `test_recommendation_has_positive_savings` — recommendation has positive savings.
- `test_large_workload_not_automatically_recommended` — large workload not automatically recommended.

### tests/test_reports.py

- `test_compare_has_model_tiers` — compare has model tiers.
- `test_link_and_private_data` — link and private data.
- `test_public_png` — public png.
- `test_bad_token` — bad token.
- `test_unique_links` — unique links.
- `test_consent_required` — consent required.
- `test_invalid_email` — invalid email.
- `test_no_forged_total` — no forged total.
- `test_report_limit` — report limit.
- `test_transactional_mail` — transactional mail.

### tests/test_routing.py

- `test_routing_recommendation_exists` — routing recommendation exists.
- `test_routing_request_distribution` — routing request distribution.
- `test_routing_positive_savings` — routing positive savings.
- `test_routing_no_double_counting` — routing no double counting.
- `test_routing_beats_current_model_discounts` — routing beats current model discounts.
- `test_frontier_workload_not_routed` — frontier workload not routed.
- `test_agentic_workload_not_routed` — agentic workload not routed.
- `test_single_request_not_routed` — single request not routed.
- `test_routing_annual_savings` — routing annual savings.

## Additional cases in tests/test_reports.py

- `test_commitment_after_optimization` checks monthly and annual amounts and excludes the conditional discount from headline savings.
- `test_commitment_public_report_and_old_snapshot` checks new and legacy share pages.
- `test_provider_coverage_and_price_integrity` checks catalog consistency, six complete provider selections and every baseline against the rate data.
