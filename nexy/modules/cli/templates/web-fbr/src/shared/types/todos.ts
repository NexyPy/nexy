export type Status = "todo" | "doing" | "done";

export type Todo = { id: number; title: string; status: Status };

export type Column = { key: Status; label: string };

/** The board as the generated client types it: the server validates the status, the type is a string. */
export type ServerBoard = { items: { id: number; title: string; status: string }[]; note?: string };
