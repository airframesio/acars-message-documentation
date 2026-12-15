// Optional source-based verification; dependencies belong to the decoder checkout.
const fs = require('node:fs');
const path = require('node:path');
const decoderRoot = path.resolve(process.argv[2]);
const catalog = JSON.parse(fs.readFileSync(process.argv[3], 'utf8'));
require(path.join(decoderRoot, 'node_modules/ts-node')).register({
  transpileOnly: true,
  project: path.join(decoderRoot, 'tsconfig.json'),
});
const { MessageDecoder } = require(path.join(decoderRoot, 'lib/MessageDecoder.ts'));
const decoder = new MessageDecoder();
const results = catalog.dispatch_checks.map(check => {
  const message = { label: check.message.label, text: check.message.text };
  if (check.message.sublabel !== null) message.sublabel = check.message.sublabel;
  const result = decoder.decode(message);
  return {
    id: check.id,
    observed: {
      decoded: result.decoded,
      decoder: { name: result.decoder.name, decodeLevel: result.decoder.decodeLevel },
      raw: result.raw,
      remaining: result.remaining,
    },
  };
});
process.stdout.write(JSON.stringify(results));
