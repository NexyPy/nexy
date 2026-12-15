import { describe, expect, it } from "vitest";

import { beside, inColumn, label, toTodos } from "./todos";

const board = {
  items: [
    { id: 1, title: "Read the docs", status: "todo" },
    { id: 2, title: "Fix the header", status: "doing" },
    { id: 3, title: "Ship it", status: "done" },
  ],
};

describe("toTodos", () => {
  it("keeps every task of the board", () => {
    expect(toTodos(board)).toHaveLength(3);
  });

  it("narrows the status to the columns", () => {
    expect(toTodos(board)[1].status).toBe("doing");
  });
});

describe("inColumn", () => {
  it("keeps only the tasks of one column", () => {
    expect(inColumn(toTodos(board), "doing").map((todo) => todo.id)).toEqual([2]);
  });

  it("is empty for a column with no task", () => {
    expect(inColumn([], "done")).toEqual([]);
  });
});

describe("beside", () => {
  it("gives the column on the right", () => {
    expect(beside("todo", 1)).toBe("doing");
  });

  it("is null at the left edge", () => {
    expect(beside("todo", -1)).toBeNull();
  });

  it("is null at the right edge", () => {
    expect(beside("done", 1)).toBeNull();
  });
});

describe("label", () => {
  it("names the column", () => {
    expect(label("doing")).toBe("Doing");
  });

  it("names nothing for no column", () => {
    expect(label(null)).toBe("");
  });
});
