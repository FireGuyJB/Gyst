"""Ready-made charts and a library of common tasks (feature 006).

This is plain Python data, not database rows: presets are the same for
everyone and only change when we edit this file, so they don't need a table.

Every task is built as a `TaskSet`, the same schema the API uses to check a
task someone types in. So a broken preset task (say, "days" with no weekdays)
raises an error as soon as this module is imported, and the tests catch it.
"""

from dataclasses import dataclass

from app.schemas import TaskSet

# Weekday numbers, as the API uses them (Monday = 0).
MON, TUE, WED, THU, FRI, SAT, SUN = range(7)
WEEKDAYS = [MON, TUE, WED, THU, FRI]


# Small helpers, one per frequency, so the content below reads like a list
# instead of a wall of keyword arguments.
def daily(title: str, minutes: int, notes: str = "") -> TaskSet:
    return TaskSet(title=title, description=notes, duration_minutes=minutes, frequency="daily")


def on(days: list[int], title: str, minutes: int, notes: str = "") -> TaskSet:
    """On specific weekdays, e.g. on([MON, THU], ...)."""
    return TaskSet(
        title=title, description=notes, duration_minutes=minutes, frequency="days", weekdays=days
    )


def weekly(times: int, title: str, minutes: int, notes: str = "") -> TaskSet:
    """`times` a week (1-6); Gyst picks the days."""
    return TaskSet(
        title=title,
        description=notes,
        duration_minutes=minutes,
        frequency="weekly",
        times_per_week=times,
    )


def per_day(times: int, title: str, minutes: int, notes: str = "") -> TaskSet:
    """Every day, `times` times (2-20)."""
    return TaskSet(
        title=title,
        description=notes,
        duration_minutes=minutes,
        frequency="per_day",
        times_per_day=times,
    )


@dataclass(frozen=True)
class PresetSupportingGoal:
    title: str
    tasks: list[TaskSet]  # exactly 8, in slot order


@dataclass(frozen=True)
class PresetChart:
    slug: str  # the id in the URL, e.g. POST /presets/run-a-marathon/goals
    title: str  # becomes the primary goal's title
    description: str
    supporting_goals: list[PresetSupportingGoal]  # exactly 8, in slot order


@dataclass(frozen=True)
class LibraryTask:
    category: str
    task: TaskSet


CHARTS: list[PresetChart] = [
    PresetChart(
        slug="run-a-marathon",
        title="Run a marathon",
        description="Go from regular runs to the finish line of 42.2 km, without getting hurt.",
        supporting_goals=[
            PresetSupportingGoal(
                "Build endurance",
                [
                    weekly(3, "Easy run", 35, "Slow enough to hold a conversation."),
                    on([SUN], "Long run", 120, "Add 1-2 km each week, then cut back every 4th."),
                    on([THU], "Tempo run", 45, "20 minutes comfortably hard in the middle."),
                    on([TUE], "Intervals", 50, "e.g. 6 x 800 m with 2 minutes easy between."),
                    weekly(1, "Hill repeats", 40),
                    weekly(1, "Cross-train: bike or swim", 45),
                    weekly(2, "Walk on a rest day", 30),
                    on([SUN], "Log weekly distance", 5),
                ],
            ),
            PresetSupportingGoal(
                "Get stronger",
                [
                    on([MON, FRI], "Leg strength workout", 30, "Squats, lunges, step-ups."),
                    weekly(3, "Core routine", 15),
                    weekly(3, "Calf raises", 5, "3 sets of 15, slow on the way down."),
                    weekly(3, "Glute bridges", 10),
                    weekly(2, "Hip mobility flow", 15),
                    weekly(2, "Push-ups", 10),
                    daily("Single-leg balance", 5),
                    daily("Plank", 5),
                ],
            ),
            PresetSupportingGoal(
                "Eat for running",
                [
                    daily("Protein-rich breakfast", 15),
                    per_day(5, "Eat a fruit or vegetable", 5),
                    on([SUN], "Prep lunches for the week", 60),
                    on([SAT], "Plan the week's meals", 20),
                    on([SAT], "Carb-rich dinner before the long run", 40),
                    weekly(3, "Snack after a run", 10, "Carbs and protein within the hour."),
                    weekly(4, "Cook dinner at home", 45),
                    weekly(1, "Practice race-day fuel", 5, "Try gels or snacks on a long run."),
                ],
            ),
            PresetSupportingGoal(
                "Recover well",
                [
                    daily("Wind down for bed", 20, "Aim for 8 hours of sleep."),
                    daily("Check in on aches and pains", 2),
                    weekly(4, "Stretch after a run", 10),
                    weekly(3, "Foam roll", 15),
                    weekly(1, "Yoga for runners", 30),
                    weekly(1, "Cold shower", 10),
                    weekly(1, "Warm bath", 20),
                    weekly(1, "Put your feet up", 30),
                ],
            ),
            PresetSupportingGoal(
                "Stay hydrated",
                [
                    per_day(8, "Drink a glass of water", 2),
                    daily("Glass of water on waking", 2),
                    daily("Fill your water bottle", 2),
                    daily("Swap a sugary drink for water", 1),
                    daily("Herbal tea in the evening", 5),
                    on([SUN], "Electrolytes after the long run", 2),
                    weekly(1, "Practice drinking on the run", 5),
                    weekly(3, "Drink before you head out", 2),
                ],
            ),
            PresetSupportingGoal(
                "Get the right gear",
                [
                    on([SUN], "Check shoe mileage", 5, "Most shoes last 500-800 km."),
                    weekly(2, "Wash running kit", 15),
                    weekly(3, "Charge watch and headphones", 5),
                    weekly(3, "Lay out kit the night before", 5),
                    weekly(1, "Research race-day shoes", 20),
                    on([SUN], "Test race kit on the long run", 5),
                    weekly(1, "Look after your feet", 10, "Blisters, nails, chafing."),
                    weekly(2, "Pack a gym bag", 5),
                ],
            ),
            PresetSupportingGoal(
                "Plan the race",
                [
                    on([SUN], "Review the training plan", 15),
                    weekly(1, "Study the race course", 20),
                    weekly(1, "Run at goal race pace", 30),
                    weekly(2, "Picture race day", 10),
                    weekly(1, "Plan race-week travel and kit", 20),
                    weekly(2, "Read about marathon training", 15),
                    weekly(3, "Write in a training journal", 5),
                    weekly(1, "Look for a tune-up 10k or half", 15),
                ],
            ),
            PresetSupportingGoal(
                "Stay motivated",
                [
                    on([SAT], "Run with a club or friend", 60),
                    weekly(1, "Share a progress update", 10),
                    weekly(2, "Listen to a running podcast", 30),
                    weekly(1, "Remind yourself why you're running", 10),
                    on([SUN], "Reward a finished week", 15),
                    weekly(1, "Plan a new route", 15),
                    weekly(1, "Thank your support crew", 5),
                    weekly(1, "Look back at your progress", 5),
                ],
            ),
        ],
    ),
    PresetChart(
        slug="learn-guitar",
        title="Learn to play guitar",
        description="From first chords to playing full songs with other people.",
        supporting_goals=[
            PresetSupportingGoal(
                "Master chords",
                [
                    daily("Practice open chords", 15, "C, G, D, A, E, Am, Em, Dm."),
                    daily("One-minute chord changes", 5, "Count clean changes between two chords."),
                    weekly(2, "Learn a new chord", 15),
                    weekly(3, "Barre chord practice", 15),
                    weekly(2, "Power chords", 10),
                    weekly(3, "Strum chord progressions", 15),
                    weekly(1, "Chord shapes up the neck", 20),
                    weekly(1, "Review your chord chart", 10),
                ],
            ),
            PresetSupportingGoal(
                "Build technique",
                [
                    daily("Finger warm-up", 5),
                    weekly(4, "Spider exercise", 10),
                    weekly(3, "Alternate picking with a metronome", 15),
                    weekly(2, "Hammer-ons and pull-offs", 10),
                    weekly(2, "Slides and bends", 10),
                    weekly(3, "Fingerpicking pattern", 15),
                    weekly(1, "Palm muting", 10),
                    on([SUN], "Raise the metronome 5 bpm", 10),
                ],
            ),
            PresetSupportingGoal(
                "Keep good rhythm",
                [
                    weekly(4, "Strum along with a metronome", 10),
                    weekly(2, "Count out loud while playing", 10),
                    weekly(2, "Learn a strumming pattern", 15),
                    weekly(2, "Play along with a drum track", 15),
                    weekly(2, "16th-note strumming", 10),
                    weekly(2, "Play over a backing track", 20),
                    weekly(1, "Clap rhythms from a song", 5),
                    daily("Tap along to music you hear", 5),
                ],
            ),
            PresetSupportingGoal(
                "Learn songs",
                [
                    weekly(3, "Learn a new song section", 20),
                    daily("Play a song from memory", 10),
                    on([SAT], "Run through every song you know", 30),
                    on([SUN], "Pick the next song to learn", 10),
                    weekly(2, "Learn a riff", 15),
                    weekly(1, "Work out a riff by ear", 30),
                    weekly(2, "Sing while you play", 15),
                    weekly(1, "Update your song list", 5),
                ],
            ),
            PresetSupportingGoal(
                "Understand theory",
                [
                    daily("Fretboard note flashcards", 5),
                    weekly(3, "Learn notes on the low E and A strings", 10),
                    weekly(2, "Major scale", 15),
                    weekly(2, "Pentatonic scale shapes", 15),
                    weekly(2, "Read tabs and chord charts", 10),
                    weekly(1, "Keys and the circle of fifths", 20),
                    weekly(1, "Find the I-IV-V in a key", 15),
                    weekly(1, "Watch a theory lesson", 20),
                ],
            ),
            PresetSupportingGoal(
                "Train your ear",
                [
                    daily("Ear-training app", 10),
                    weekly(3, "Tune by ear", 5),
                    weekly(2, "Name intervals", 10),
                    weekly(2, "Sing a scale", 5),
                    weekly(2, "Hear major vs minor", 5),
                    weekly(1, "Name the chords in a song", 15),
                    weekly(2, "Play back a melody", 15),
                    weekly(1, "Listen closely to an album", 45),
                ],
            ),
            PresetSupportingGoal(
                "Practice smart",
                [
                    daily("Set a goal for today's practice", 2),
                    daily("Keep a practice log", 3),
                    daily("Keep the guitar on a stand", 1, "Easy to grab, so you play more."),
                    weekly(3, "Slow practice on the hardest bit", 10),
                    weekly(1, "Record yourself", 15),
                    weekly(1, "Listen back to a recording", 15),
                    on([SUN], "Weekly practice review", 15),
                    on([SUN], "Clean and check the guitar", 10),
                ],
            ),
            PresetSupportingGoal(
                "Play with others",
                [
                    on([WED], "Lesson with a teacher", 45),
                    on([SAT], "Jam with a friend", 60),
                    weekly(1, "Play for family or friends", 15),
                    weekly(1, "Watch a live performance", 30),
                    weekly(1, "Post in a guitar community", 15),
                    weekly(1, "Prepare an open-mic song", 30),
                    weekly(1, "Learn a duet part", 20),
                    weekly(1, "Share a recording", 10),
                ],
            ),
        ],
    ),
    PresetChart(
        slug="get-fit",
        title="Get fit and strong",
        description="Build strength, fitness and healthy habits that last.",
        supporting_goals=[
            PresetSupportingGoal(
                "Build strength",
                [
                    on([MON, WED, FRI], "Full-body workout", 45),
                    weekly(3, "Squats", 10),
                    daily("Push-ups", 5),
                    weekly(3, "Rows or pull-ups", 10),
                    weekly(2, "Deadlift practice", 15, "Light weight, perfect form."),
                    weekly(3, "Log your lifts", 5),
                    on([MON], "Add weight or reps", 5),
                    weekly(2, "Dead hangs for grip", 5),
                ],
            ),
            PresetSupportingGoal(
                "Improve cardio",
                [
                    daily("Brisk walk", 30),
                    weekly(3, "Cycle or jog", 30),
                    on([TUE], "HIIT session", 20),
                    daily("Take the stairs", 5),
                    weekly(1, "Swim", 45),
                    weekly(1, "Play a sport or dance", 60),
                    weekly(2, "Jump rope", 10),
                    weekly(2, "Walk during a phone call", 20),
                ],
            ),
            PresetSupportingGoal(
                "Move freely",
                [
                    daily("Morning stretch", 10),
                    on([THU], "Yoga class", 60),
                    weekly(3, "Hip openers", 10),
                    weekly(3, "Shoulder mobility", 10),
                    weekly(2, "Foam roll", 15),
                    per_day(3, "Desk stretch break", 3),
                    daily("Deep squat hold", 3),
                    per_day(4, "Posture check", 1),
                ],
            ),
            PresetSupportingGoal(
                "Eat well",
                [
                    per_day(3, "Protein with every meal", 5),
                    on([SUN], "Meal prep", 90),
                    on(WEEKDAYS, "Pack a healthy lunch", 10),
                    daily("Swap a snack for fruit or nuts", 2),
                    weekly(5, "Cook dinner at home", 40),
                    daily("Log what you eat", 10),
                    on([SAT], "Grocery shop with a list", 45),
                    daily("Eat one meal without screens", 20),
                ],
            ),
            PresetSupportingGoal(
                "Sleep better",
                [
                    daily("Go to bed at the same time", 5),
                    daily("No screens 30 minutes before bed", 30),
                    daily("Morning daylight", 10, "Get outside within an hour of waking."),
                    daily("No caffeine after 2pm", 1),
                    daily("Wind-down routine", 15),
                    daily("Sleep journal", 2),
                    weekly(2, "Tidy the bedroom", 10),
                    on([SAT], "Wash the bedding", 20),
                ],
            ),
            PresetSupportingGoal(
                "Track progress",
                [
                    on([MON], "Weigh in or take measurements", 5),
                    weekly(1, "Progress photo", 5),
                    weekly(1, "Fitness test: max push-ups", 10),
                    on([SUN], "Review the week", 15),
                    weekly(3, "Check resting heart rate", 2),
                    on([SUN], "Set next week's targets", 10),
                    daily("Check your step count", 1),
                    weekly(4, "Log your workout", 5),
                ],
            ),
            PresetSupportingGoal(
                "Build habits",
                [
                    on([SUN], "Schedule the week's workouts", 10),
                    weekly(3, "Lay out workout clothes", 5),
                    weekly(3, "Pack your gym bag", 5),
                    daily("Tick off your habit tracker", 1),
                    daily("Do 2 minutes on low-energy days", 2, "Starting is the hard part."),
                    weekly(1, "Work out with a friend", 45),
                    weekly(1, "Read a fitness article", 15),
                    weekly(1, "Reflect on what's working", 10),
                ],
            ),
            PresetSupportingGoal(
                "Recover",
                [
                    weekly(2, "Rest-day walk", 30),
                    weekly(1, "Self-massage", 20),
                    daily("Breathing exercise", 5),
                    weekly(3, "Cold shower", 5),
                    weekly(1, "Sauna or hot bath", 20),
                    daily("Check soreness and adjust", 2),
                    weekly(1, "Nap", 20),
                    daily("Meditate", 10),
                ],
            ),
        ],
    ),
    PresetChart(
        slug="launch-a-side-project",
        title="Launch a side project",
        description="Turn an idea into something real people use, around a day job.",
        supporting_goals=[
            PresetSupportingGoal(
                "Sharpen the idea",
                [
                    weekly(1, "Write the problem in one sentence", 15),
                    weekly(2, "Talk to a potential user", 30),
                    weekly(1, "Research competitors", 45),
                    weekly(1, "List your riskiest assumptions", 20),
                    weekly(1, "Refine your pitch", 15),
                    daily("Jot down ideas", 5),
                    weekly(1, "Sketch features", 30),
                    on([MON], "Pick this week's focus", 10),
                ],
            ),
            PresetSupportingGoal(
                "Build it",
                [
                    weekly(4, "Deep work session", 90),
                    weekly(3, "Ship one small change", 30),
                    weekly(2, "Fix a bug", 30),
                    weekly(2, "Write tests", 30),
                    weekly(1, "Deploy", 20),
                    weekly(1, "Tidy up the code", 30),
                    daily("Update the to-do list", 5),
                    weekly(1, "Learn a tool you need", 45),
                ],
            ),
            PresetSupportingGoal(
                "Design it",
                [
                    weekly(1, "Sketch screens on paper", 30),
                    weekly(1, "Polish one screen", 45),
                    weekly(2, "Collect design inspiration", 15),
                    weekly(1, "Check accessibility", 20),
                    weekly(1, "Write clear copy for a page", 30),
                    weekly(1, "Test on a phone", 15),
                    weekly(1, "Review your style guide", 15),
                    weekly(1, "Watch someone use it", 30),
                ],
            ),
            PresetSupportingGoal(
                "Test with users",
                [
                    weekly(2, "Get feedback from a user", 30),
                    weekly(1, "Run a short survey", 30),
                    on([FRI], "Review analytics", 15),
                    daily("Answer user emails", 10),
                    on([MON], "Track your key number", 10, "Sign-ups, active users or sales."),
                    weekly(1, "Run a small experiment", 60),
                    on([FRI], "Write down what you learned", 20),
                    weekly(1, "Ask for a testimonial", 10),
                ],
            ),
            PresetSupportingGoal(
                "Spread the word",
                [
                    weekly(3, "Post an update", 15),
                    weekly(1, "Write a blog post", 90),
                    weekly(1, "Send a newsletter", 30),
                    weekly(3, "Help out in an online community", 15),
                    weekly(2, "Reach out to one person", 20),
                    weekly(1, "Improve the landing page", 45),
                    weekly(1, "Record a demo", 30),
                    weekly(1, "Plan the launch announcement", 30),
                ],
            ),
            PresetSupportingGoal(
                "Protect your time",
                [
                    on([SUN], "Block project time in your calendar", 15),
                    on([SUN], "Plan the week", 30),
                    daily("Pick today's one task", 5),
                    weekly(4, "Phone in another room while you work", 1),
                    daily("Say no to one distraction", 1),
                    daily("Log time spent", 2),
                    weekly(2, "Clear your inbox", 20),
                    weekly(1, "Take an evening fully off", 5, "Rest keeps the project going."),
                ],
            ),
            PresetSupportingGoal(
                "Handle money and admin",
                [
                    weekly(1, "Track expenses", 15),
                    weekly(1, "Review pricing", 30),
                    weekly(1, "Check payments and invoices", 15),
                    weekly(1, "Back up your data", 10),
                    weekly(1, "Check domains and subscriptions", 10),
                    weekly(1, "Keep privacy and terms up to date", 20),
                    weekly(1, "File receipts", 10),
                    on([FRI], "Check progress on revenue", 10),
                ],
            ),
            PresetSupportingGoal(
                "Keep going",
                [
                    weekly(1, "Share progress with a friend", 15),
                    weekly(1, "Meet other makers", 60),
                    weekly(1, "Celebrate something you shipped", 10),
                    weekly(2, "Read about other makers", 20),
                    daily("Journal wins and blockers", 5),
                    weekly(2, "Walk to clear your head", 30),
                    weekly(1, "Remind yourself why you started", 10),
                    weekly(1, "Ask for help when stuck", 15),
                ],
            ),
        ],
    ),
    PresetChart(
        slug="read-more",
        title="Read 24 books this year",
        description="Make reading a daily habit and get more out of every book.",
        supporting_goals=[
            PresetSupportingGoal(
                "Build the habit",
                [
                    daily("Read before bed", 20),
                    daily("Read with your morning coffee", 15),
                    on(WEEKDAYS, "Read on the commute", 20),
                    daily("Carry a book with you", 1),
                    daily("Note pages read", 2),
                    on([SAT], "Long reading session", 60),
                    weekly(3, "Phone-free reading", 30),
                    on([SUN], "Check your reading streak", 2),
                ],
            ),
            PresetSupportingGoal(
                "Choose good books",
                [
                    weekly(1, "Browse a bookshop or library", 30),
                    weekly(1, "Update your to-read list", 10),
                    weekly(1, "Read book reviews", 15),
                    weekly(1, "Ask a friend for a recommendation", 5),
                    weekly(1, "Sample a first chapter", 15),
                    weekly(1, "Pick your next book", 10),
                    weekly(1, "Pick one book outside your comfort zone", 10),
                    weekly(1, "Read a book newsletter", 10),
                ],
            ),
            PresetSupportingGoal(
                "Make time to read",
                [
                    daily("Swap scrolling for reading", 15),
                    weekly(3, "Read on your lunch break", 20),
                    weekly(3, "Audiobook on a walk", 30),
                    weekly(2, "Audiobook during chores", 30),
                    on([SUN], "Schedule reading time", 5),
                    weekly(3, "Wake up 15 minutes early to read", 15),
                    daily("Read while you wait", 5),
                    weekly(2, "Skip TV for a book", 45),
                ],
            ),
            PresetSupportingGoal(
                "Understand more",
                [
                    weekly(3, "Take notes as you read", 10),
                    weekly(2, "Summarize a chapter", 10),
                    weekly(1, "Review your highlights", 15),
                    weekly(3, "Look up new words", 5),
                    weekly(1, "Write a short review", 20),
                    weekly(1, "Explain an idea to someone", 10),
                    weekly(1, "Mind-map a nonfiction book", 20),
                    weekly(1, "Reread a favorite passage", 15),
                ],
            ),
            PresetSupportingGoal(
                "Read widely",
                [
                    weekly(2, "Read a classic", 30),
                    weekly(2, "Read a nonfiction chapter", 30),
                    daily("Read a poem", 5),
                    weekly(2, "Read a long-form article", 20),
                    weekly(1, "Read a short story", 30),
                    weekly(1, "Read an author from another country", 30),
                    weekly(1, "Read a biography", 30),
                    weekly(1, "Read a graphic novel", 30),
                ],
            ),
            PresetSupportingGoal(
                "Share what you read",
                [
                    weekly(1, "Book club", 60),
                    weekly(1, "Post a review", 15),
                    weekly(1, "Talk about a book with a friend", 20),
                    weekly(1, "Recommend a book", 5),
                    weekly(2, "Read aloud to someone", 15),
                    weekly(1, "Swap or lend a book", 15),
                    weekly(1, "Follow other readers online", 10),
                    on([SUN], "Write a reading update", 10),
                ],
            ),
            PresetSupportingGoal(
                "Set up for reading",
                [
                    weekly(1, "Tidy your reading spot", 15),
                    weekly(1, "Charge your e-reader", 2),
                    weekly(1, "Return library books", 15),
                    weekly(1, "Organize your bookshelf", 20),
                    daily("Turn on do-not-disturb to read", 1),
                    daily("Make a drink to read with", 5),
                    weekly(1, "Give away books you won't read", 15),
                    daily("Leave a book where you relax", 1),
                ],
            ),
            PresetSupportingGoal(
                "Track progress",
                [
                    weekly(1, "Log finished books", 10),
                    on([SUN], "Check your pace", 5, "24 books is about one every two weeks."),
                    weekly(1, "Rate a finished book", 5),
                    weekly(1, "Plan the next month's reading", 15),
                    weekly(1, "Celebrate a finished book", 10),
                    weekly(2, "Save a favorite quote", 5),
                    weekly(1, "Update your reading app", 5),
                    daily("Set today's page target", 2),
                ],
            ),
        ],
    ),
]


TASK_LIBRARY: list[LibraryTask] = [
    # Fitness
    LibraryTask("Fitness", weekly(3, "Go for a run", 30)),
    LibraryTask("Fitness", on([MON, WED, FRI], "Strength workout", 45)),
    LibraryTask("Fitness", weekly(2, "Yoga", 30)),
    LibraryTask("Fitness", daily("Walk 30 minutes", 30)),
    LibraryTask("Fitness", daily("Stretch", 10)),
    LibraryTask("Fitness", weekly(2, "Bike ride", 45)),
    LibraryTask("Fitness", daily("Push-ups", 5)),
    # Health
    LibraryTask("Health", per_day(8, "Drink a glass of water", 2)),
    LibraryTask("Health", daily("Take vitamins", 1)),
    LibraryTask("Health", daily("Floss", 3)),
    LibraryTask("Health", per_day(3, "Eat a vegetable with each meal", 5)),
    LibraryTask("Health", daily("Go to bed on time", 5)),
    LibraryTask("Health", on([SUN], "Meal prep", 90)),
    LibraryTask("Health", weekly(4, "Cook dinner at home", 45)),
    # Learning
    LibraryTask("Learning", daily("Read", 20)),
    LibraryTask("Learning", daily("Practice a language", 15)),
    LibraryTask("Learning", weekly(3, "Online course lesson", 30)),
    LibraryTask("Learning", daily("Practice an instrument", 20)),
    LibraryTask("Learning", weekly(3, "Listen to a podcast", 30)),
    LibraryTask("Learning", daily("Write in a journal", 10)),
    LibraryTask("Learning", daily("Learn a new word", 5)),
    # Work
    LibraryTask("Work", on(WEEKDAYS, "Plan tomorrow", 10)),
    LibraryTask("Work", per_day(2, "Clear your inbox", 15)),
    LibraryTask("Work", weekly(4, "Deep work block", 90)),
    LibraryTask("Work", on([FRI], "Weekly review", 30)),
    LibraryTask("Work", weekly(1, "Update your CV or portfolio", 30)),
    LibraryTask("Work", weekly(1, "Reach out to a contact", 30)),
    LibraryTask("Work", per_day(4, "Screen break", 5)),
    # Home
    LibraryTask("Home", daily("Tidy for 10 minutes", 10)),
    LibraryTask("Home", weekly(2, "Do the laundry", 30)),
    LibraryTask("Home", daily("Wash the dishes", 15)),
    LibraryTask("Home", on([MON, THU], "Water the plants", 5)),
    LibraryTask("Home", weekly(1, "Vacuum", 30)),
    LibraryTask("Home", on([TUE], "Take out the recycling", 5)),
    LibraryTask("Home", on([SAT], "Clean the bathroom", 30)),
    LibraryTask("Home", on([SAT], "Grocery shop", 45)),
    # Mind
    LibraryTask("Mind", daily("Meditate", 10)),
    LibraryTask("Mind", daily("Write three things you're grateful for", 5)),
    LibraryTask("Mind", weekly(2, "Call a friend or family member", 20)),
    LibraryTask("Mind", daily("Spend time outside", 20)),
    LibraryTask("Mind", weekly(1, "Screen-free evening", 120)),
    LibraryTask("Mind", per_day(3, "Breathing exercise", 2)),
]
