import type { Column, ServerBoard, Status, Todo } from "../types/todos";

export const COLUMNS: Column[] = [
  { key: "todo", label: "To do" },
  { key: "doing", label: "Doing" },
  { key: "done", label: "Done" },
];

export const EMPTY: Record<Status, string> = {
  todo: "Nothing to do. Add a first task.",
  doing: "Nothing in progress. Move a task here.",
  done: "Nothing done yet.",
};

export const LOADING = "Asking the server for the tasks...";

/** The board items with their status narrowed to the three columns. */
export function toTodos(board: ServerBoard): Todo[] {
  return board.items.map((todo) => ({ ...todo, status: todo.status as Status }));
}

export function inColumn(items: Todo[], status: Status): Todo[] {
  return items.filter((todo) => todo.status === status);
}

/** The column next to this one, or null at an edge of the board. */
export function beside(status: Status, step: -1 | 1): Status | null {
  const index = COLUMNS.findIndex((column) => column.key === status);
  return COLUMNS[index + step]?.key ?? null;
}

export function label(status: Status | null): string {
  return COLUMNS.find((column) => column.key === status)?.label ?? "";
}

/** The line shown when a call never reached the server, or the server refused it. */
export function reason(error: Error): string {
  return `No answer from the server: ${error.message}`;
}

/** Gives the focus back to a card after the board re-renders: the element that had it is gone. */
export function focusCard(id: number): void {
  requestAnimationFrame(() => {
    document.querySelector<HTMLElement>(`[data-card="${id}"]`)?.focus();
  });
}
