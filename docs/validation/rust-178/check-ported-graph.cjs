// FR// Authentifier la nouvelle garde avant de rejouer la conservation historique.
// EN// Authenticate the new guard before replaying historical preservation.
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const guard = path.resolve(__dirname, '../../../Scripts/check-rustix-rustsec.py');
if (crypto.createHash('sha256').update(fs.readFileSync(guard)).digest('hex') !== 'baa9e28525358b3900ff95b0d7adb2511ccb1c00056530254569c7b7b7f8750d') {
  throw new Error('AssertionError: Rustix guard bytes changed');
}
execFileSync('python3', [guard], { stdio: 'inherit', timeout: 600000 });
