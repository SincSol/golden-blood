import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';

function standalone(bytes) {
  const module = new WebAssembly.Module(bytes);
  const imports = WebAssembly.Module.imports(module);
  assert.deepEqual(imports, [], 'Unexpected Wasm host imports: ' + JSON.stringify(imports));
  return new WebAssembly.Instance(module).exports;
}

// A valid module importing env.f must fail before instantiation.
const importsHostFunction = Buffer.from('0061736d0100000001040160000002090103656e7601660000', 'hex');
assert.throws(() => standalone(importsHostFunction), /Unexpected Wasm host imports/);

const probe = standalone(readFileSync(process.argv[2]));
assert.equal(probe.golden_probe(), 42);
console.log('No host imports. golden_probe() returned 42.');
