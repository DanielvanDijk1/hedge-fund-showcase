# Lessons learned

These are the main things building this personal research tool taught me. They
are drawn from how the project is actually built and documented, not from
trading results. Nothing here is a claim about performance. Not financial
advice.

## 1. Pin the data, not just the code

Early on it was easy to rerun a backtest, get a slightly different answer, and
not know why. The fix was to treat the input dataset as something that must be
pinned: every research run now takes a single snapshot of the price table,
hashes its bytes, and keeps that file alongside the results. A run manifest
records the dataset hash, a hash of the configuration, the code revision (and
whether the working tree was dirty), and the Python and package versions. If
two runs disagree, I can see exactly which input changed. A pinned snapshot
also means that later edits to the warehouse cannot silently alter an old
result.

## 2. Keep runs separate and distinguish complete from interrupted outputs

Outputs go into a fresh, uniquely named folder per run, and the tooling refuses
to overwrite an existing destination. The run manifest has an explicit status:
a folder marked "running" is treated as interrupted or unknown, never as
success, and "completed" is only written after every artefact has been saved.
That sounds bureaucratic for a hobby project, but it stopped me from comparing
a finished run with a half-written one.

## 3. Look-ahead bias hides in the calendar, not just the formula

The signal is computed from prices up to the last trading day of the month, and
the trade is modelled at the *next* session's open. The signal also skips the
most recent month. Those two rules make sure the backtest never uses a price it
could not have known at decision time. The walk-forward experiments apply the
same discipline to parameter choice: parameters are selected on training data
only, candidates are scored on the same shared dates starting from cash, and
the documentation is explicit that results do not authorise tuning against the
final test window.

## 4. Ensure human approval for dangerous steps

The execution path defaults to a dry run that never contacts the broker. A real
paper submission needs an explicit confirmation flag *and* an environment
"kill switch" set to a specific value, and it refuses to start while any
operational risk limit is still unset. Risk limits live in a separate file from
the strategy rules, so tightening a limit never changes the strategy and vice
versa. The executor does not retry, cancel or replace orders; a rejected or
uncertain order stops the run and requires a human to reconcile against the
broker before anything else happens. Making the risky step slow and manual was
the point.

## 5. Freeze the strategy before you rehearse it

The paper-trading candidate is a frozen, versioned manifest. The target
generator, validator and executor all check the manifest's hash, and the
validator checks that the generated targets match the frozen rules (correct
symbols, five holdings, equal weights). Any change to the strategy has to be a
new version that is evaluated separately. This keeps "I tweaked something to
make the paper results look better" from happening by accident.

## 6. Paper trading is a rehearsal, not evidence

Paper fills are simulated, orders are market orders rather than the modelled
opening price, and the monitoring tools deliberately refuse to report turnover
or trading costs as verified figures because a submission record is not proof
of a fill. The project treats paper trading as a test of the *process* — can I
generate, validate, submit, reconcile and monitor a rebalance without a
mistake? — rather than as a measure of returns. Testing the process thoroughly
before any real money would be involved was the whole reason to build the
tooling, and it remains a personal research project with no live trading.

## 7. Use consistent selection criteria

The current project chooses and ranks configurations in three different ways:

- The baseline portfolio configuration (252-day lookback, 21-day skip, top five
  stocks with equal weights) uses straightforward settings chosen to test the
  infrastructure. It was not selected by maximising a research metric.
- The published parameter-sweep table ranks configurations by in-sample Sharpe.
- Walk-forward reselection uses a
  [composite training score](strategy.md#walk-forward-optimisation).

These are distinct choices, but their different objectives make the results
harder to compare directly.

For future strategies, I intend to use one explicitly documented composite
score to select a portfolio configuration, rank parameter-sweep candidates and
reselect parameters in walk-forward training windows. Here, choosing a
portfolio configuration means settings such as the holding count. The
stock-level momentum ranking stays as it is; an aggregate performance score
does not replace it.

- Define the score, its coefficients and the selection procedure before
  evaluating the relevant test windows.
- Select configurations using only the permitted research or training data, not
  the subsequent test results.
- Keep the selected configuration fixed within each test window, and keep the
  separate frozen-manifest requirements for paper execution.
- For each of the three decisions, show the total score and all three
  components: Sharpe ratio, annualised return (%) and maximum drawdown (%).
  Label whether the figures are training, validation or test results.

Showing the components exposes trade-offs that a single score can hide. The
weights express research preferences: one consistent score improves
comparability, but does not prove that the weights or the selected
configuration are optimal.
