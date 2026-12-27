// The one place the frontend talks to the Gyst API.
//
// Pages call these typed functions instead of using fetch() directly. That keeps
// URLs, JSON handling and error handling in one file, and if the API changes
// there's one place to update. (Why the browser calls the API directly: see
// docs/decisions/0005-client-side-api-calls.md.)

// NEXT_PUBLIC_ variables are copied into the browser's JavaScript when the app
// is built or the dev server starts. Set it in frontend/.env.local to override.
export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

/** A goal, as the API returns it (matches GoalRead in backend/app/schemas.py). */
export type Goal = {
  id: number;
  title: string;
  color: string; // a palette name (src/lib/colors.ts)
  created_at: string; // ISO 8601 timestamp in UTC, e.g. "2026-11-24T22:09:40Z"
};

/** A supporting goal in one of the 8 slots (matches SupportingGoalRead). */
export type SupportingGoal = {
  id: number;
  goal_id: number;
  position: number; // 0-7, clockwise from the top-left of the grid
  title: string;
  color: string;
};

/** A goal with its supporting goals (matches GoalDetail). Empty slots are missing. */
export type GoalDetail = Goal & { supporting_goals: SupportingGoal[] };

/** The API couldn't be reached at all: it's not running, or the network is down. */
export class ApiUnreachableError extends Error {
  constructor() {
    super("Can't reach the Gyst API");
    this.name = "ApiUnreachableError";
  }
}

/** The API answered, but with an error status (e.g. 422 for invalid input). */
export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    // fetch() only throws when no response came back at all.
    throw new ApiUnreachableError();
  }

  if (!response.ok) {
    throw new ApiError(response.status, `The API returned ${response.status}`);
  }
  // 204 No Content (e.g. after a DELETE) has no body to parse.
  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}

/** Turn any error from this file into a sentence for the user. */
export function describeError(error: unknown, invalidInput: string): string {
  if (error instanceof ApiUnreachableError) {
    return "Can't reach the Gyst API. Is the backend running?";
  }
  if (error instanceof ApiError && error.status === 422) {
    return invalidInput;
  }
  return "Something went wrong. Please try again.";
}

/** GET /goals: all goals, newest first. */
export function listGoals(): Promise<Goal[]> {
  return request<Goal[]>("/goals");
}

/** POST /goals: save a new goal. The API trims the title and checks its length. */
export function createGoal(title: string): Promise<Goal> {
  return request<Goal>("/goals", {
    method: "POST",
    body: JSON.stringify({ title }),
  });
}

/** GET /goals/{id}: one goal with its supporting goals. */
export function getGoal(id: string | number): Promise<GoalDetail> {
  return request<GoalDetail>(`/goals/${id}`);
}

/** PATCH /goals/{id}: rename a goal, change its color, or both. Leave a field out to keep it. */
export function updateGoal(
  id: number,
  changes: { title?: string; color?: string },
): Promise<Goal> {
  return request<Goal>(`/goals/${id}`, {
    method: "PATCH",
    body: JSON.stringify(changes),
  });
}

/** DELETE /goals/{id}: delete a goal along with its supporting goals and tasks. */
export function deleteGoal(id: number): Promise<void> {
  return request<void>(`/goals/${id}`, { method: "DELETE" });
}

/**
 * PUT /goals/{id}/supporting-goals/{position}: fill a slot, rename it, or
 * recolor it. Leave `color` out to keep the current one (new slots get a random one).
 */
export function setSupportingGoal(
  goalId: number,
  position: number,
  title: string,
  color?: string,
): Promise<SupportingGoal> {
  return request<SupportingGoal>(`/goals/${goalId}/supporting-goals/${position}`, {
    method: "PUT",
    body: JSON.stringify({ title, color }),
  });
}

/** DELETE /goals/{id}/supporting-goals/{position}: empty a slot. */
export function clearSupportingGoal(goalId: number, position: number): Promise<void> {
  return request<void>(`/goals/${goalId}/supporting-goals/${position}`, { method: "DELETE" });
}

/** How often a task happens (matches Frequency in backend/app/schemas.py). */
export type Frequency = "daily" | "days" | "weekly" | "per_day" | "once";

/** What you send to save a task (matches TaskSet). Weekdays: Monday = 0. */
export type TaskInput = {
  title: string;
  description: string;
  duration_minutes: number;
  frequency: Frequency;
  weekdays: number[]; // only for "days"
  times_per_week: number | null; // only for "weekly"
  times_per_day: number | null; // only for "per_day"
};

/** A task as the API returns it (matches TaskRead). */
export type Task = TaskInput & {
  id: number;
  supporting_goal_id: number;
  position: number;
  /** The weekdays it lands on this week. For "weekly" tasks Gyst picks them. */
  scheduled_days: number[];
};

/** A supporting goal with its tasks (matches SupportingGoalDetail). */
export type SupportingGoalDetail = {
  id: number;
  goal_id: number;
  goal_title: string;
  position: number;
  title: string;
  color: string; // its tasks use the muted shade of this
  tasks: Task[];
};

/** GET /supporting-goals/{id}: one supporting goal with its tasks. */
export function getSupportingGoal(id: string | number): Promise<SupportingGoalDetail> {
  return request<SupportingGoalDetail>(`/supporting-goals/${id}`);
}

/** PUT /supporting-goals/{id}/tasks/{position}: fill a task slot or replace it. */
export function setTask(supportingGoalId: number, position: number, task: TaskInput): Promise<Task> {
  return request<Task>(`/supporting-goals/${supportingGoalId}/tasks/${position}`, {
    method: "PUT",
    body: JSON.stringify(task),
  });
}

/** DELETE /supporting-goals/{id}/tasks/{position}: empty a task slot. */
export function clearTask(supportingGoalId: number, position: number): Promise<void> {
  return request<void>(`/supporting-goals/${supportingGoalId}/tasks/${position}`, {
    method: "DELETE",
  });
}

// --- Daily checklist (feature 005) ---

/** One task on a day's checklist (matches ChecklistItem in backend/app/schemas.py). */
export type ChecklistItem = {
  task_id: number;
  title: string;
  duration_minutes: number;
  frequency: Frequency;
  done: number; // times done that day, never more than `target`
  target: number; // times to do it that day: times_per_day for "per_day", else 1
  supporting_goal_id: number;
  supporting_goal_title: string;
  color: string; // the supporting goal's color
  goal_id: number;
  goal_title: string;
};

/** This week's done / total for one supporting goal (matches SupportingGoalProgress). */
export type SupportingGoalProgress = {
  id: number;
  title: string;
  color: string;
  done: number;
  total: number;
};

/** This week's progress for a primary goal (matches GoalProgress). */
export type GoalProgress = {
  goal_id: number;
  title: string;
  color: string;
  done: number;
  total: number;
  supporting_goals: SupportingGoalProgress[];
};

/** A day's checklist and this week's progress (matches ChecklistRead). */
export type Checklist = {
  date: string; // "YYYY-MM-DD"
  items: ChecklistItem[];
  progress: GoalProgress[];
};

/** GET /checklist?date=YYYY-MM-DD: the tasks on that day, from every goal. */
export function getChecklist(date: string): Promise<Checklist> {
  return request<Checklist>(`/checklist?date=${date}`);
}

/** PUT /tasks/{id}/completions/{date}: how many times a task was done that day (0 un-ticks it). */
export async function setCompletion(taskId: number, date: string, count: number): Promise<void> {
  await request(`/tasks/${taskId}/completions/${date}`, {
    method: "PUT",
    body: JSON.stringify({ count }),
  });
}

// --- Presets: ready-made charts and the task library (feature 006) ---

/** A ready-made chart in the picker (matches PresetSummary). */
export type PresetSummary = {
  slug: string; // the id to create it with
  title: string;
  description: string;
};

/** A common task to fill the task form with (matches LibraryTaskRead). */
export type LibraryTask = TaskInput & { category: string };

/** GET /presets: the ready-made charts (without their tasks). */
export function listPresets(): Promise<PresetSummary[]> {
  return request<PresetSummary[]>("/presets");
}

/** POST /presets/{slug}/goals: create a full goal (8 x 8 tasks) from a chart. */
export function createGoalFromPreset(slug: string): Promise<Goal> {
  return request<Goal>(`/presets/${slug}/goals`, { method: "POST" });
}

/** GET /task-library: common tasks, each with a category. */
export function getTaskLibrary(): Promise<LibraryTask[]> {
  return request<LibraryTask[]>("/task-library");
}
