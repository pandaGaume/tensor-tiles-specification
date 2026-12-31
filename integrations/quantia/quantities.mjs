// Review adapter for descriptor metadata. No tensor, time-scale or CRS engine.
import { readFileSync } from "node:fs";
import { Quantity, resolveUnit, Temperature, TemperatureDelta } from "@spacexr/quantia";

const profile = JSON.parse(readFileSync(new URL("./profile.json", import.meta.url), "utf8"));

function resolve(tag) {
    const unit = tag && resolveUnit(tag);
    if (!unit) throw new TypeError("Unsupported or unregistered Quantia tag");
    return unit;
}

export function convert(value, from, to) {
    const a = resolve(from), b = resolve(to);
    if (from.quantity !== to.quantity) throw new TypeError("Incompatible quantities");
    if (from.quantity === "Temperature") return new Temperature(value, a).getValue(b);
    if (from.quantity === "TemperatureDelta") return new TemperatureDelta(value, a).getValue(b);
    const result = Quantity.Convert(value, a, b);
    if (!Number.isFinite(result)) throw new RangeError("Conversion overflow");
    return result;
}

export function describe(d) {
    if (!Object.hasOwn(profile.cases, d.id)) throw new TypeError("Unknown fixture");
    const rule = profile.cases[d.id];
    const out = [];
    for (const section of ["axes", "fields"]) {
        const roles = rule[section];
        const names = new Set(d[section].map(item => item.name));
        if (names.size !== d[section].length || names.size !== Object.keys(roles).length)
            throw new TypeError("Unexpected or duplicate names");
        for (const {name, unit} of d[section]) {
            if (!Object.hasOwn(roles, name)) throw new TypeError("Unknown role");
            const role = roles[name];
            const entry = profile.units[role];
            if (unit !== entry.token) throw new TypeError("Unit mismatch for " + name);
            if (entry.tag) resolve(entry.tag);
            out.push({section, name, role, tag: entry.tag && {...entry.tag}});
        }
    }
    return {entries: out, context: structuredClone(rule.context ?? {})};
}
