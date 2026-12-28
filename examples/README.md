# Record one screening decision

[Example A](decision-v1.json) encodes the first scorecard from Table 2. It is a constructed example. A row in each list of masks or outcomes corresponds to one entry in the arm’s repeat order. The first bit in each string belongs to task 01. A one in a mask marks an eligible or valid cell. A one in an outcome string marks a pass. Each individual attempt can be identified by the arm, task and repeat ID.

The denominator counts valid scored cells in that arm. Separate the eligible task list, tasks used for paired comparisons and cells included in each reported score if they differ. For incomplete data mark missing outcomes explicitly, preserve each valid mask and explain the exclusions. Never turn a missing score into a zero. The analysis in this repository applies only to complete panels. In the example the final result is null because the later rounds of testing never ran.

Record the revision that made the original decision, any rerun or migration, the scoring configuration and the code that exported the row. Say which trials were copied, refreshed or deferred. Use stable, anonymized task IDs across arms. Keep the record private unless you have permission to share it. The [issue form](https://github.com/tirtilaklak/rsibench-first-attempt/issues/new?template=decision.yml) also accepts a report of a failed check without task-level details.
