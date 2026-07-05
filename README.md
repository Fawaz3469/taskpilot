# TaskPilot

A command-line planner that turns a messy task dump into a prioritized, time-blocked day.

You write tasks the way you think them — "finish slides by 3pm, call dentist 15min, gym?? maybe" — and TaskPilot parses the deadlines, durations and maybes, decides what matters most, and schedules your day around your working hours. If an Anthropic API key is set, Claude does the prioritizing. Without one, a built-in rule engine takes over, so it always works, even offline.

Runs on macOS, Windows and Linux. Python 3.9+.

## Install

```bash
pip install .           # core
pip install ".[ai]"     # with AI prioritization
```

## Usage

```bash
taskpilot init-config                    # set your working hours
taskpilot plan --file examples/tasks.txt # or just `taskpilot plan` and type
taskpilot list                           # view the plan
taskpilot done t3                        # mark a task done
```

Every plan is exported as a markdown file, and unfinished tasks roll over to the next plan automatically.

## How it works, in simple words

Imagine your day is a lunchbox and your tasks are the food. Right now you're standing there with your hands full — sandwich, apple, juice, chips — trying to hold everything at once and dropping half of it. TaskPilot is the friend who says "give all that to me."

You tell it what you have to do, in your own words, like you'd text a friend. It reads your words and understands them — "by 3pm" means there's a deadline, "2h" means it's a big task, "maybe" means you're not sure. Then it thinks about what actually matters — the thing your boss is waiting for is more important than watering the plants. Then it packs your lunchbox: the important, urgent stuff goes in first, gets the good morning spots. The small stuff fills the gaps. Lunch stays untouched, no one packs over your lunch. If everything doesn't fit, it tells you the truth — "these won't fit today" — instead of squeezing and lying to you. And tomorrow, whatever you didn't finish is quietly back in the pile, waiting.

That's it. You dump, it packs, you follow.

## Configuration

Working hours, lunch and break lengths live in `~/.taskpilot/config.yaml`, created by `init-config`.

## Privacy

Everything is stored locally in `~/.taskpilot/`. The only network call is the optional AI scoring, and it sends task titles only.

## Development

```bash
pip install -e ".[dev]"
pytest
```

---

enjoy guyzz - a fawaz code
