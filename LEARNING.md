# When can a failed task safely run again?

A worker starts an operation that could change something outside its queue. The worker then disappears. The queue can tell us that the worker lost its claim. What would tell us whether repeating the operation would duplicate it?

## Read the local experiment

The [verification record](docs/VERIFICATION.md) describes fifty local processes competing for tickets in one SQLite database. Six received distinct claims and forty-four received none. A separate recovery exercise blocked an automatic retry after the worker recorded the start of an effect. An obsolete completion was refused when a replacement took over.

Run the [synthetic trial](examples/execution_queue_trial.py) from the repository root.

```sh
python3 examples/execution_queue_trial.py
```

The default run uses twelve contenders. Look for `uncertain_not_retried` and `obsolete_worker_fenced` in the recovery result. Both should be true. The trial uses a temporary database and makes no external change.

## Follow one attempt

Imagine a job that publishes one notice. Each claim receives a number called a fence. It distinguishes successive attempts at the same job.

1. Attempt 7 records the start of publication. Its lease expires without a receipt. Its outcome becomes uncertain.
2. A lookup finds no notice. Attempt 7 might still finish. A second publication could now produce two notices.
3. The responsible operator establishes that attempt 7 has stopped and obtains evidence that publication did not occur. Reconciliation for fence 7 can make the ticket ready again if time and attempts remain.
4. Attempt 8 starts. A delayed report about attempt 7 arrives. The report can be accurate and still say nothing about attempt 8.

The [queue contract](docs/EXECUTION_QUEUE.md) requires the current fence, evidence of the outcome and confirmation that the old attempt cannot still act. The caller supplies that confirmation. SQLite cannot determine whether a remote operation has stopped.

## Try the decision yourself

Attempt 8 has also lost its lease after starting publication. Decide what the operator can conclude in each independent case.

| Observation | Decision and reason |
| --- | --- |
| Attempt 7 definitely failed, and its worker stopped. | Keep attempt 8 uncertain. The evidence refers to an older fence. |
| No notice is visible. Attempt 8 may still finish. | Keep the ticket uncertain. Absence at one instant does not rule out later completion. |
| The notice exists, is tied to attempt 8 and that attempt has stopped. | An authorised reconciler can record `applied` for fence 8 and close the local ticket successfully. |
| Attempt 8 has stopped without publishing. Its final allowed attempt is spent. | Evidence supports `not_applied`. The exhausted ticket becomes `dead`. |

The contention count measures local ownership under the configured limits. It gives no estimate of production throughput. A local ticket cannot prevent another system from issuing the same operation. A coordinator must also block redispatch while the outcome remains uncertain.
