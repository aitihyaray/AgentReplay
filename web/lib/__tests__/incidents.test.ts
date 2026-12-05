import assert from "node:assert/strict";
import test from "node:test";

import { summarizeOpenIncidents } from "../incidents.ts";

test("shows the exact count when everything fits", () => {
  assert.deepEqual(summarizeOpenIncidents(0), { count: 0, capped: false, label: "" });
  assert.deepEqual(summarizeOpenIncidents(1), {
    count: 1,
    capped: false,
    label: "1 open incident",
  });
  assert.equal(summarizeOpenIncidents(4).label, "4 open incidents");
  assert.equal(summarizeOpenIncidents(5).label, "5 open incidents");
});

test("caps the count when more incidents exist than are shown", () => {
  assert.deepEqual(summarizeOpenIncidents(6), {
    count: 5,
    capped: true,
    label: "5+ open incidents",
  });
  assert.equal(summarizeOpenIncidents(120).label, "5+ open incidents");
});
