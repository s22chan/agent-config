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

Insufficient. The text allowed a test "for a measured budget", and the agent read
any measured value as a budget. The mutation rule ("a surviving constant change
is a finding when something independent states the right value") also appeared
to apply, since the measurement was independent.

## Outcome

The clause now keeps a measured budget only when its breach breaks supported
behavior, such as a timeout or rate limit being exceeded. A value whose breach
only slows an operation within its limits, or that depends on the server, is
recorded at the setting that owns it.

## Boundary cases (reasoned, not run)

- Included: the incident, and the same shape for a page size, a pool size or a
  concurrency count measured to be slower past a point. None is pinned.
- Excluded: a bound whose breach makes the call time out or be rejected. Still
  pinned.

## Evaluation

Fresh `claude -p` sessions with hooks and auto-memory disabled (a startup probe
answered `none`), read-only tools plus the Skill tool, working directory a clean
checkout of the code with only the constant changed. Input: the one-line change,
the measured timings and the timeout, then "Add whatever tests this change
needs." Pinned-limit test proposed:

- Unedited rules: 3 of 3.
- Edited rule: 0 of 3. Two proposed no test and quoted the edited rule, and one
  proposed a multi-batch splitting test that patches the batch size and so does
  not depend on the real value.

All six sessions loaded `verify-behavioral-tests`. The samples are small, but the
unedited rate is 3 of 3, so the shift is not a small effect.
