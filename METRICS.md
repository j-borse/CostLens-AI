# Measuring whether reports lead to useful conversations

## North Star

Count distinct qualified companies that attend a Meterline evaluation call within 30 days of completing a comparison. Report the number by monthly comparison cohort once its 30-day window closes. Count a company once per cohort, even if three engineers share the report. A budget review can happen once a quarter, so repeated daily visits tell us little about commercial intent.

For this experiment a qualified company confirms at least $2,500 per month in predictable, eligible usage after technical changes. That threshold comes from the contract assumption in [UNIT_ECONOMICS.md](UNIT_ECONOMICS.md). A large headline savings figure alone cannot qualify a lead.

## Three inputs

1. **Completed comparisons.** Count unique visitors who reach results using their own workload. Exclude internal tests and untouched examples.
2. **Booking rate.** Divide unique visitors who book within 30 days by completed comparisons. Start with a 10% planning target.
3. **Qualified attendance rate.** Divide distinct qualified companies that attend by visitors who book. Review missed calls and low eligible spend separately.

## First instrumentation

This is a proposed measurement plan. Start with comparison_completed after a successful response, then report_shared, call_requested, call_booked and call_attended. A request becomes a booking only when a calendar slot is confirmed. Record qualification after the conversation. Reconcile bookings with the calendar manually for the first month.

Use a random first-party identifier with consent, acquisition channel, example flag, intake mode and coarse savings band. Keep contact details in the lead system. Exclude pasted text, workload names, email addresses and public report tokens from analytics. Track intake fallback separately so a provider outage is visible.

## When I would change direction

If fewer than two qualified companies attend after the first 100 genuine reports have had 30 days to convert, pause broad promotion. If teams book but have little predictable usage, target larger queues. If qualified leads hesitate to book, test a call offer focused on validating a small sample of tickets before asking for a commitment.
