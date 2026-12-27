import { colors } from '@hiking/shared';
import type { MapProps } from '@maplibre/maplibre-react-native';

type Style = Exclude<MapProps['mapStyle'], string>;

const c = colors.board;
const font = ['IBMPlexSansKR-SemiBold'];
const peakNames = ['하백운대', '중백운대', '상백운대', '나한대', '의상대', '공주봉'];

/** Sinov uslubi. To'liq taxta uslubi 4-qadamda. `root`: xarita papkasi, "/" bilan tugaydi. */
export function mapStyle(root: string): Style {
  return {
    version: 8,
    glyphs: `${root}glyphs/{fontstack}/{range}.pbf`,
    sprite: `${root}sprite`,
    sources: {
      soyosan: {
        type: 'vector',
        url: `pmtiles://${root}map.pmtiles`,
        attribution: '© OpenStreetMap',
      },
    },
    layers: [
      { id: 'background', type: 'background', paint: { 'background-color': c.background } },
      {
        id: 'waterways',
        type: 'line',
        source: 'soyosan',
        'source-layer': 'waterways',
        paint: { 'line-color': '#4A7FA5', 'line-width': 1.5 },
      },
      {
        id: 'roads',
        type: 'line',
        source: 'soyosan',
        'source-layer': 'roads',
        paint: { 'line-color': '#6B615B', 'line-width': 1.5 },
      },
      {
        id: 'trails',
        type: 'line',
        source: 'soyosan',
        'source-layer': 'trails',
        paint: { 'line-color': c.textSecondary, 'line-width': 1.5, 'line-dasharray': [3, 2] },
      },
      {
        id: 'courses',
        type: 'line',
        source: 'soyosan',
        'source-layer': 'courses',
        layout: { 'line-join': 'round', 'line-cap': 'round' },
        paint: {
          'line-width': 4,
          'line-offset': ['match', ['get', 'difficulty'], 'easy', -4, 'hard', 4, 0],
          'line-color': [
            'match',
            ['get', 'difficulty'],
            'easy',
            c.easy,
            'medium',
            c.medium,
            c.hard,
          ],
        },
      },
      {
        id: 'springs',
        type: 'symbol',
        source: 'soyosan',
        'source-layer': 'facilities',
        minzoom: 14,
        filter: ['==', ['get', 'kind'], 'spring'],
        layout: { 'icon-image': 'spring', 'icon-size': 0.7 },
      },
      {
        id: 'points',
        type: 'symbol',
        source: 'soyosan',
        'source-layer': 'board_points',
        filter: ['!', ['in', ['get', 'name'], ['literal', peakNames]]],
        layout: {
          'icon-image': 'point',
          'icon-size': 0.6,
          'icon-allow-overlap': true,
          'text-field': ['get', 'name'],
          'text-font': font,
          'text-size': 13,
          'text-anchor': 'left',
          'text-offset': [0.9, 0],
          'text-optional': true,
        },
        paint: { 'text-color': c.text, 'text-halo-color': c.outline, 'text-halo-width': 1.5 },
      },
      {
        id: 'peaks',
        type: 'symbol',
        source: 'soyosan',
        'source-layer': 'peaks',
        layout: {
          'icon-image': 'peak',
          'icon-allow-overlap': true,
          'text-field': [
            'format',
            ['coalesce', ['get', 'board_name'], ['get', 'name']],
            {},
            '\n',
            {},
            ['concat', ['get', 'osm_ele'], 'm'],
            {},
          ],
          'text-font': font,
          'text-size': 15,
          'text-anchor': 'top',
          'text-offset': [0, 0.9],
          'text-optional': true,
        },
        paint: { 'text-color': c.text, 'text-halo-color': c.outline, 'text-halo-width': 1.5 },
      },
    ],
  };
}
