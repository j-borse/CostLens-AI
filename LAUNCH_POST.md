# What does it cost to label a support ticket?

A team sends 100,000 tickets a month to a general-purpose model. Each ticket averages 2,000 input and 500 output tokens. At $2 per million input tokens and $10 per million output tokens, that is $900 a month. Which change would you test first?

I built [CostLens AI](https://cost-lens-ai.vercel.app/) to answer that question one queue at a time. Describe the work or enter numbers manually. Review the assumptions, then compare eligible models and see where the estimated savings come from.

In my [worked example](README.md), switching models accounts for $855 of the estimated monthly reduction. Caching and batching together account for about $9.83 more. That split tells me where to spend my first hour. I would replay tricky tickets on the cheaper models and count how often they send an urgent case to the wrong queue.

Try one workload with your own volumes. Leave customer messages and secrets out. If you share the result, remember that anyone with the link can see your models, volumes and estimates.

What would you need to measure before trusting a cheaper model with that queue?
