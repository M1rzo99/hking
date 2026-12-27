const { getDefaultConfig } = require('expo/metro-config');

const config = getDefaultConfig(__dirname);
// Oflayn xarita fayllari
config.resolver.assetExts.push('pmtiles', 'pbf', 'bin');

module.exports = config;
