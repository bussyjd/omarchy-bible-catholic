const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const context = { console, Math, String, Array, Object };
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "Emergence.js"), "utf8"), context, { filename: "Emergence.js" });

test("every simulation stays modest, in bounds and finite", () => {
  for (let index = 0; index < context.SIMS.length; index++) {
    for (const [width, height] of [[760, 640], [1600, 1000], [3840, 2160]]) {
      const sim = context.create(index, width, height, 1, 7);
      assert.equal(sim.kind, context.SIMS[index].key);
      assert.ok(sim.count >= 60 && sim.count <= 260, `${sim.kind} has ${sim.count} points`);
      assert.ok(sim.interval >= 33, "no quicker than thirty steps a second");
      for (let step = 0; step < 200; step++) sim.step(33);
      for (let i = 0; i < sim.count; i++) {
        assert.ok(sim.x[i] >= 0 && sim.x[i] <= width && sim.y[i] >= 0 && sim.y[i] <= height, `${sim.kind} point ${i} left the field`);
        assert.ok(sim.alpha[i] >= 0 && sim.alpha[i] <= 1 && sim.glow[i] >= 0 && sim.glow[i] <= 1);
        assert.ok(Number.isFinite(sim.angle[i]) && sim.size[i] > 0);
      }
    }
  }
});

test("the same seed gives the same still frame", () => {
  const a = context.create(0, 800, 600, 1, context.seedOf("2026-12-09:0"));
  const b = context.create(0, 800, 600, 1, context.seedOf("2026-12-09:0"));
  assert.deepEqual(Array.from(a.x), Array.from(b.x));
  assert.deepEqual(Array.from(a.glow), Array.from(b.glow));
  const c = context.create(0, 800, 600, 1, context.seedOf("2026-12-10:0"));
  assert.notDeepEqual(Array.from(a.x), Array.from(c.x));
});

test("the picker wraps round", () => {
  assert.equal(context.simIndex(-1), context.SIMS.length - 1);
  assert.equal(context.simIndex(context.SIMS.length), 0);
});
