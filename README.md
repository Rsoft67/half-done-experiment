# half-done-experiment

The computer that drives a lab stops in the middle of an experiment. When it comes back, one command was sent to an instrument and nobody knows if it was done. Sending it again can put twice the liquid in a well. Moving on can leave the well empty, and the result will look normal.

This is a small Python program for that moment. The instruments are simulated.

**The idea:** write each step in a journal before and after sending it. After a restart, a step without an answer is a doubt. Then:

- ask the instrument, if it can say what it has already done;
- if it cannot, stop that well only and ask a person to look. The other wells go on.

**The trial** (`python trial.py`): 24 wells, 72 steps, the computer is stopped at each of the 216 possible moments, one per run.

| After a restart | Runs with a step done twice | Runs with a missing step nobody sees | Runs where a person is asked |
|---|---|---|---|
| send it again | 72 | 0 | 0 |
| move on | 0 | 72 | 0 |
| ask the instrument | **0** | **0** | 48 |

The shares follow from the three moments I can stop at in each step, so they say nothing about how often it happens in a real lab. What the trial checks is that no moment was forgotten. A test also stops the computer 2 to 12 times in the same experiment, even while it recovers, 2,000 times: still no double and no hidden gap.

The 48 runs are the price of one old pump that cannot answer. No software removes that doubt. In a real lab, I would look at that pump first: a counter or a balance next to it is worth more than cleverer code.

```
python trial.py
python test_lab.py   # 5 tests
```

## Limits

- Simulated instruments: a command is done fully or not at all. A real pump can stop halfway.
- One computer, one step at a time. No scheduling, no waiting times between steps.
- A well in doubt waits, and some reagents do not like to wait.
