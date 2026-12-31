// Fixed reference vector only. This is not a general Tensor Tiles decoder.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { EPBError, MemoryStream, PBReader, PBWriter, WireType } from "@cyanmycelium/protobuf";

const hex = readFileSync(new URL("../../examples/grid.hex", import.meta.url), "utf8");
const fixture = Buffer.from(hex.replace(/\s/g, ""), "hex");

function read(bytes, consume) {
    const reader = new PBReader(new MemoryStream(bytes));
    consume(reader);
    assert.equal(reader.readTag(), false);
    assert.equal(reader.error, EPBError.None);
}

function tag(reader, number) {
    assert.equal(reader.readTag(), true);
    assert.equal(reader.fieldNumber, number);
    return reader;
}

function readAddress(bytes, expected) {
    read(bytes, r => {
        const levels = new Uint32Array(1);
        const indices = new BigUint64Array(2);
        assert.equal(tag(r, 2).readPacked(WireType.VARINT, v => v.readUint32(), levels), 1);
        assert.equal(tag(r, 3).readPacked(WireType.VARINT, v => v.readUint64BigInt(), indices), 2);
        assert.deepEqual([...levels], [0]);
        assert.deepEqual([...indices], expected);
    });
}

function writeAddress(w, indices) {
    w.writeTag(2, WireType.LEN);
    w.writePacked([0], (p, x) => p.writeUint32(x));
    w.writeTag(3, WireType.LEN);
    w.writePacked(indices, (p, x) => p.writeUint64BigInt(x));
}

const origin = [0n, 0n];
let samples;
read(fixture, tile => {
    assert.equal(tag(tile, 1).readUint32(), 1);
    readAddress(tag(tile, 2).readBytes(), origin);
    read(tag(tile, 3).readBytes(), field => {
        assert.equal(tag(field, 1).readUint32(), 1);
        read(tag(field, 2).readBytes(), tensor => {
            assert.equal(tag(tensor, 1).readInt64BigInt(), 2n);
            assert.equal(tag(tensor, 1).readInt64BigInt(), 2n);
            assert.equal(tag(tensor, 2).readInt32(), 1);
            samples = tag(tensor, 9).readBytes();
            assert.equal(samples.length, 16);
            const view = new DataView(samples.buffer, samples.byteOffset, samples.byteLength);
            assert.deepEqual([0,4,8,12].map(i => view.getFloat32(i, true)), [1,2,3,4]);
        });
    });
});

const writer = new PBWriter();
writer.writeTag(1, WireType.VARINT);
writer.writeUint32(1);
writer.writeTag(2, WireType.LEN);
writer.writeSubMessage(a => writeAddress(a, origin));
writer.writeTag(3, WireType.LEN);
writer.writeSubMessage(field => {
    field.writeTag(1, WireType.VARINT);
    field.writeUint32(1);
    field.writeTag(2, WireType.LEN);
    field.writeSubMessage(tensor => {
        for (const dim of [2n, 2n]) {
            tensor.writeTag(1, WireType.VARINT);
            tensor.writeInt64BigInt(dim);
        }
        tensor.writeTag(2, WireType.VARINT);
        tensor.writeInt32(1);
        tensor.writeTag(9, WireType.LEN);
        tensor.writeBytes(samples);
    });
});
assert.deepEqual(Buffer.from(writer.finish()), fixture);

// Wire precision only. These indices are outside the 2 x 2 grid.
const large = [2n ** 53n + 1n, 2n ** 64n - 1n];
const address = new PBWriter();
writeAddress(address, large);
readAddress(address.finish(), large);
console.log("PASS: grid read/write and packed uint64 precision");
