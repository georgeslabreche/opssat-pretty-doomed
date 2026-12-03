"""Run time of a model in an EM run, with the clock steps of the EM (issue #142).

This module has no dependencies outside the Python standard library, so that
the unit tests run without matplotlib.
"""


SAMPLE_S = 1.0  # sample period of resource.csv in the run script


def clock_steps(times):
    """Return (time before the step, seconds) for each backward step of the clock in a list of sample times.

    The run script times each model with date +%s. When the clock steps back
    during a model, exit.txt has a run time that is too short by the step.
    The run script samples resource.csv every SAMPLE_S, so the sample after
    the step is one period after the sample before it: the step is the jump
    back between the time stamps plus one period.
    """
    return [(times[i - 1], (times[i - 1] - times[i]).total_seconds() + SAMPLE_S)
            for i in range(1, len(times)) if times[i] < times[i - 1]]


def run_seconds(seconds, span, steps, only_model):
    """Run time of a model from exit.txt, with the backward clock steps during the model added back."""
    if seconds is None:
        return None
    if only_model:
        return seconds + sum(d for _, d in steps)
    return seconds + sum(d for t, d in steps if span and span[0] <= t <= span[1])
