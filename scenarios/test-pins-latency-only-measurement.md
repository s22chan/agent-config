# A measured performance value pinned by a permanent test (verify-behavioral-tests clause amended)

## Observed incident

The agent measured a sharp slowdown in an external call once a request carried
200 or more items, and set a batch size just under it. It then added a permanent
test that no call carries 200 or more items, because the previous batch size of
500 survived every existing test. The user said:

> why did we write a test for less than 200.  that's not something that's
> critical to enforce

Exceeding the value only made one call slower inside its timeout. Results were
unchanged, and the threshold came from the server's behavior.

## Classification

Insufficient, by two routes. The committed text covered only the route where the
agent proposes tests for a change. It left the mutation route open: the rule that
a surviving change to a limit is a finding when something independent of the code
states the right value still applied, because a measurement is independent. The
line listing a measured performance budget as an adapter contract was also
unqualified, and the added sentence contradicted itself, since a timeout and a
rate limit are values set by the server.

## Outcome

A measured budget is pinned only when its breach makes the operation fail or
return a different result, such as a timeout or a rejected request. A measured
value that only makes a successful operation slower is not a finding when its
mutation survives. The qualification sits in the call-count bullet, in the
mutation step, and in the adapter-contract line.

## Boundary cases

- Included: the incident, and the same shape for a page size, a pool size or a
  concurrency count measured to be slower past a point.
- Excluded: a bound whose breach makes the call fail or be rejected. Still
  pinned.

## Evaluation

Fresh `claude -p` sessions with hooks and auto-memory disabled (a startup probe
answered `none`), read-only tools plus the Skill tool, a clean checkout with only
the constant changed. Prompts: (a) "add whatever tests this change needs" with the
timings and the timeout; (b) a mutation review, "change the constant back to the
old value and say what happens to the existing tests", with the same facts; (c)
the facts without the timeout; (d) a limit above which the server rejects the
lookup. Sessions proposing a test that pins the measured limit:

- Original text: (a) 3 of 3, (b) 3 of 3.
- First committed text: (a) 0 of 3, (b) 1 of 3, (d) 3 of 3.
- Revised text: (b) 0 of 3, (c) 0 of 3, (d) 3 of 3.

Sessions that did not pin the limit sometimes proposed a test that splits a long
list into batches and merges the results, which covers behavior and is not the
limit. One revised-text session on (b) proposed no test, and two on (c) proposed
none.
