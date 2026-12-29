'use strict';

// Preload only in the local EveryInc CLI process. In this release --ipv4
// selects a wildcard address. Its Studio uses the renderer's cached config.
const {createRequire} = require('node:module');
const path = require('node:path');
const project = createRequire(path.resolve('package.json'));
const cli = createRequire(project.resolve('@remotion/cli'));
const studio = createRequire(cli.resolve('@remotion/studio-server'));

// Webpack's lazy compiler opens its own ephemeral wildcard listener,
// independent of Studio's port config. Compile eagerly in this CLI only.
const {Config} = project('@remotion/cli/config');
Config.overrideWebpackConfig((config) => ({
  ...config,
  experiments: {...config.experiments, lazyCompilation: false},
}));

// The pinned lockfile can install different copies beneath the CLI and Studio.
for (const from of [cli, studio]) {
  const {version} = from('@remotion/renderer/package.json');
  if (!['4.0.448', '4.0.449', '4.0.450'].includes(version)) {
    throw new Error('Check loopback support for renderer ' + version + ' before starting Studio.');
  }
  const {getPortConfig} = from('@remotion/renderer').RenderInternals;
  const config = getPortConfig(true);
  config.host = '127.0.0.1';
  config.hostsToTry = [config.host];
  if (getPortConfig(false) !== config) {
    throw new Error('This Remotion build does not share the expected local server configuration.');
  }
}
