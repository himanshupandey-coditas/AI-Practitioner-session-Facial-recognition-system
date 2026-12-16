# Test traceability

86 of 96 test cases from the module test plans are automated; 10 are manual.

| Case | How | Test | Note |
| --- | --- | --- | --- |
| TC-1.1.1 | Automated | test_m1_m2.py::test_new_joiner_syncs |  |
| TC-1.1.2 | Automated | test_m1_m2.py::test_leaver_is_deactivated_and_refused |  |
| TC-1.1.3 | Automated | test_m1_m2.py::test_person_in_both_sources_is_one_employee |  |
| TC-1.2.1 | Automated | test_m1_m2.py::test_new_interview_syncs |  |
| TC-1.2.2 | Automated | test_m1_m2.py::test_moved_interview |  |
| TC-1.2.3 | Automated | test_m1_m2.py::test_cancelled_interview_removes_access |  |
| TC-1.3.1 | Automated | test_m1_m2.py::test_source_outage_alerts_and_keeps_data |  |
| TC-1.3.2 | Automated | test_m1_m2.py::test_partial_run_loads_valid_rows |  |
| TC-1.3.3 | Automated | test_m1_m2.py::test_recovery_without_duplicates |  |
| TC-2.1.1 | Automated | test_m1_m2.py::test_consent_is_stored_with_notice_version |  |
| TC-2.1.2 | Automated | test_m1_m2.py::test_no_template_without_consent |  |
| TC-2.1.3 | Automated | test_m1_m2.py::test_notice_states_purpose_retention_and_alternative |  |
| TC-2.1.4 | Automated | test_m1_m2.py::test_no_template_without_consent |  |
| TC-2.2.1 | Automated | test_m1_m2.py::test_bad_photo_is_rejected_with_reason | Simulated photo flags |
| TC-2.2.2 | Automated | test_m1_m2.py::test_bad_photo_is_rejected_with_reason | Simulated photo flags |
| TC-2.2.3 | Automated | test_m1_m2.py::test_replacement_photo |  |
| TC-2.3.1 | Automated | test_m1_m2.py::test_withdrawal_deletes_template_and_stops_matching |  |
| TC-2.3.2 | Automated | test_m1_m2.py::test_guard_route_after_withdrawal |  |
| TC-2.3.3 | Automated | test_m1_m2.py::test_withdrawal_deletes_template_and_stops_matching |  |
| TC-2.4.1 | Automated | test_m1_m2.py::test_candidate_template_expires |  |
| TC-2.4.2 | Automated | test_m1_m2.py::test_deleted_within_24_hours_not_before_visit_ends |  |
| TC-2.4.3 | Automated | test_m1_m2.py::test_candidate_template_expires |  |
| TC-2.4.4 | Manual |  | Not applicable: there is no separate gate server holding a copy |
| TC-3.1.1 | Automated | test_m3_m4_m5.py::test_enrolled_employee_is_admitted_and_logged | Simulated matcher only |
| TC-3.1.2 | Manual |  | Needs a real face engine |
| TC-3.1.3 | Manual |  | Needs a real face engine |
| TC-3.1.4 | Manual |  | Needs a real face engine |
| TC-3.1.5 | Manual |  | Needs a real face engine |
| TC-3.2.1 | Automated | test_m3_m4_m5.py::test_spoof_is_refused_and_guard_alerted | Simulated; does not prove anti-spoofing |
| TC-3.2.2 | Automated | test_m3_m4_m5.py::test_spoof_is_refused_and_guard_alerted | Simulated; does not prove anti-spoofing |
| TC-3.2.3 | Automated | test_m3_m4_m5.py::test_spoof_is_refused_and_guard_alerted | Simulated; does not prove anti-spoofing |
| TC-3.2.4 | Manual |  | Needs a real camera and person |
| TC-3.3.1 | Manual |  | Needs a real face engine and volunteers |
| TC-3.3.2 | Manual |  | Needs a real face engine and volunteers |
| TC-3.3.3 | Manual |  | Needs a real camera |
| TC-4.1.1 | Automated | test_m3_m4_m5.py::test_exactly_60_minutes_early |  |
| TC-4.1.2 | Automated | test_m3_m4_m5.py::test_61_minutes_early |  |
| TC-4.1.3 | Automated | test_m3_m4_m5.py::test_day_before_interview |  |
| TC-4.1.4 | Automated | test_m3_m4_m5.py::test_session_ends_at_end_of_day |  |
| TC-4.2.1 | Automated | test_m3_m4_m5.py::test_stranger_refused_and_guard_alerted_after_two_retries |  |
| TC-4.2.2 | Automated | test_m3_m4_m5.py::test_inactive_employee_refused |  |
| TC-4.2.3 | Automated | test_m3_m4_m5.py::test_close_match_goes_to_guard |  |
| TC-4.2.4 | Automated | test_m3_m4_m5.py::test_enrolled_employee_is_admitted_and_logged |  |
| TC-4.2.5 | Automated | test_m3_m4_m5.py::test_500_decisions_under_100_ms |  |
| TC-4.3.1 | Automated | test_m3_m4_m5.py::test_entry_continues_when_sources_are_down_all_day |  |
| TC-4.3.2 | Automated | test_m3_m4_m5.py::test_entry_continues_when_sources_are_down_all_day |  |
| TC-4.3.3 | Automated | test_m3_m4_m5.py::test_gate_stays_closed_when_decision_fails |  |
| TC-5.1.1 | Automated | test_m3_m4_m5.py::test_one_passage_then_closed |  |
| TC-5.1.2 | Automated | test_m3_m4_m5.py::test_tailgating_raises_alert |  |
| TC-5.1.3 | Automated | test_m3_m4_m5.py::test_barrier_closes_if_nobody_passes |  |
| TC-5.1.4 | Manual |  | Needs gate hardware |
| TC-5.2.1 | Automated | test_m3_m4_m5.py::test_screen_messages |  |
| TC-5.2.2 | Automated | test_m3_m4_m5.py::test_screen_messages |  |
| TC-5.2.3 | Automated | test_m3_m4_m5.py::test_screen_shows_no_personal_data |  |
| TC-5.3.1 | Automated | test_m3_m4_m5.py::test_barrier_releases_and_restores | Simulated barrier |
| TC-5.3.2 | Automated | test_m3_m4_m5.py::test_barrier_releases_and_restores | Simulated barrier |
| TC-5.3.3 | Automated | test_m3_m4_m5.py::test_exit_works_with_facegate_stopped |  |
| TC-5.3.4 | Automated | test_m3_m4_m5.py::test_barrier_releases_and_restores |  |
| TC-6.1.1 | Automated | test_m6_m7.py::test_refusal_appears_with_reason_lane_and_time |  |
| TC-6.1.2 | Automated | test_m6_m7.py::test_two_lanes_oldest_first |  |
| TC-6.1.3 | Automated | test_m6_m7.py::test_roles_cannot_read_beyond_their_screens |  |
| TC-6.2.1 | Automated | test_m6_m7.py::test_override_needs_admin_then_opens |  |
| TC-6.2.2 | Automated | test_m6_m7.py::test_override_without_reason |  |
| TC-6.2.3 | Automated | test_m6_m7.py::test_nobody_outside_the_records_or_inactive |  |
| TC-6.3.1 | Automated | test_m6_m7.py::test_qr_invite |  |
| TC-6.3.2 | Automated | test_m6_m7.py::test_employee_id |  |
| TC-6.3.3 | Automated | test_m6_m7.py::test_invite_for_another_day_or_forged |  |
| TC-7.1.1 | Automated | test_m6_m7.py::test_attempt_fields_are_stored |  |
| TC-7.1.2 | Automated | test_m6_m7.py::test_duplicate_stored_once |  |
| TC-7.1.3 | Automated | test_m6_m7.py::test_late_event_keeps_original_time |  |
| TC-7.2.1 | Automated | test_m6_m7.py::test_override_needs_admin_then_opens |  |
| TC-7.2.2 | Automated | test_m6_m7.py::test_setting_change_and_export_name_the_actor |  |
| TC-7.2.3 | Automated | test_m6_m7.py::test_audit_events_cannot_be_edited |  |
| TC-7.3.1 | Automated | test_m6_m7.py::test_templates_and_captures_are_encrypted | PARTIAL: templates and captures only. Event rows are not field-encrypted and there is no TLS |
| TC-7.3.2 | Automated | test_m6_m7.py::test_refused_images_deleted_after_7_days |  |
| TC-7.3.3 | Automated | test_m6_m7.py::test_roles_cannot_read_beyond_their_screens |  |
| TC-8.1.1 | Automated | test_m8_m9.py::test_dashboard_totals |  |
| TC-8.1.2 | Automated | test_m8_m9.py::test_empty_day |  |
| TC-8.2.1 | Automated | test_m8_m9.py::test_filtered_export_is_logged |  |
| TC-8.2.2 | Automated | test_m8_m9.py::test_filtered_export_is_logged |  |
| TC-8.2.3 | Automated | test_m8_m9.py::test_formula_injection_is_neutralised |  |
| TC-8.3.1 | Automated | test_m8_m9.py::test_arrival_notice_only_on_admission |  |
| TC-8.3.2 | Automated | test_m8_m9.py::test_arrival_notice_only_on_admission |  |
| TC-8.3.3 | Automated | test_m8_m9.py::test_recruiter_sees_candidates_only |  |
| TC-8.4.1 | Automated | test_m8_m9.py::test_noshow_at_30_minutes |  |
| TC-8.4.2 | Automated | test_m8_m9.py::test_noshow_at_30_minutes |  |
| TC-8.4.3 | Automated | test_m8_m9.py::test_late_arrival_leaves_the_list |  |
| TC-9.1.1 | Automated | test_m8_m9.py::test_each_role_sees_its_screens |  |
| TC-9.1.2 | Automated | test_m8_m9.py::test_user_without_role_gets_nothing |  |
| TC-9.1.3 | Automated | test_m8_m9.py::test_guard_cannot_open_admin_address |  |
| TC-9.2.1 | Automated | test_m8_m9.py::test_threshold_change_applies_and_is_recorded |  |
| TC-9.2.2 | Automated | test_m8_m9.py::test_impossible_threshold_rejected |  |
| TC-9.2.3 | Automated | test_m8_m9.py::test_guard_cannot_change_settings |  |
| TC-9.3.1 | Automated | test_m8_m9.py::test_outage_alert_and_recovery |  |
| TC-9.3.2 | Automated | test_m8_m9.py::test_outage_alert_and_recovery |  |
| TC-9.3.3 | Automated | test_m8_m9.py::test_availability_matches_known_outage |  |
