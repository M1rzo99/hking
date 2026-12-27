import { colors, messages, type Locale } from '@hiking/shared';
import {
  Camera,
  GeoJSONSource,
  Layer,
  Map as MapView,
  type CameraRef,
} from '@maplibre/maplibre-react-native';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { AppState, Pressable, StyleSheet, Text, View } from 'react-native';

import { installMap } from './map/install';
import { mapStyle } from './map/style';
import { blocking, findProblems, fixProblem, type Problem } from './track/checks';
import { lastSession, sessionLine, sessionStats, type Session, type Stats } from './track/db';
import {
  gpsLost,
  lastSaveError,
  recorderState,
  resumeRecording,
  startRecording,
  stopRecording,
  type RecorderState,
} from './track/recorder';

const locale: Locale = Intl.DateTimeFormat().resolvedOptions().locale.startsWith('ko')
  ? 'ko'
  : 'en';
const text = messages[locale].track;
const c = colors.board;

type Snapshot = {
  state: RecorderState;
  session: Session | null;
  stats: Stats | null;
  line: [number, number][];
};

const errorText = (error: unknown) => (error instanceof Error ? error.message : String(error));

const wholeSecond = () => Math.floor(Date.now() / 1000) * 1000;

function duration(ms: number): string {
  const s = Math.max(0, Math.round(ms / 1000));
  const two = (n: number) => String(n).padStart(2, '0');
  return `${Math.floor(s / 3600)}:${two(Math.floor(s / 60) % 60)}:${two(s % 60)}`;
}

const percent = (level: number | null) => (level === null ? '–' : `${Math.round(level * 100)}%`);

export default function TrackTestScreen() {
  const [mapRoot, setMapRoot] = useState<string | null>(null);
  const [problems, setProblems] = useState<Problem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [noGps, setNoGps] = useState(false);
  const [busy, setBusy] = useState(false);
  const [now, setNow] = useState(wholeSecond);
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null);
  const camera = useRef<CameraRef>(null);

  const refresh = useCallback(async () => {
    try {
      const state = await recorderState();
      const session = lastSession();
      const stats = session && sessionStats(session.id);
      setSnapshot((old) => ({
        state,
        session,
        stats,
        line:
          old && old.session?.id === session?.id && old.stats?.count === stats?.count
            ? old.line
            : session
              ? sessionLine(session.id)
              : [],
      }));
      setNow(wholeSecond());
      setNoGps(state === 'recording' && gpsLost());
      const failed = lastSaveError();
      if (failed) setError(failed);
    } catch (cause) {
      setError(errorText(cause));
    }
  }, []);

  const recheck = useCallback(async () => {
    try {
      const found = await findProblems();
      setProblems(found);
      return found;
    } catch (cause) {
      setError(errorText(cause));
      return null;
    }
  }, []);

  useEffect(() => {
    installMap().then(setMapRoot, (cause) => setError(errorText(cause)));
    // Sozlamadan qaytganda holat darhol yangilanadi
    const onActive = () => {
      void refresh();
      void recheck();
    };
    onActive();
    const subscription = AppState.addEventListener('change', (state) => {
      if (state === 'active') onActive();
    });
    const timer = setInterval(() => {
      if (AppState.currentState === 'active') void refresh();
    }, 2000);
    // Soat doim +1 dan yuradi: qiymat faqat soniya almashganda o'zgaradi, baza o'qilmaydi
    const clock = setInterval(() => {
      if (AppState.currentState === 'active') setNow(wholeSecond());
    }, 250);
    return () => {
      subscription.remove();
      clearInterval(timer);
      clearInterval(clock);
    };
  }, [recheck, refresh]);

  const run = async (action: () => Promise<void>) => {
    setBusy(true);
    setError(null);
    try {
      await action();
    } catch (cause) {
      setError(errorText(cause));
    }
    await refresh();
    await recheck();
    setBusy(false);
  };

  const begin = (action: (locale: Locale) => Promise<void>) =>
    run(async () => {
      const found = await recheck();
      if (found && !found.some((problem) => blocking.includes(problem))) await action(locale);
    });

  const style = useMemo(() => (mapRoot ? mapStyle(mapRoot) : null), [mapRoot]);
  const { state, session, stats, line } = snapshot ?? {
    state: 'idle',
    session: null,
    stats: null,
    line: [],
  };
  const last = line.at(-1);
  const blocked = problems.some((problem) => blocking.includes(problem));

  return (
    <View style={styles.screen}>
      <StatusBar style="light" />
      <Text style={styles.title}>{text.title}</Text>

      <View style={styles.map}>
        {style && (
          <MapView
            style={StyleSheet.absoluteFill}
            mapStyle={style}
            attribution={false}
            logo={false}
            onDidFailLoadingMap={() => setError(text.mapFailed)}
          >
            <Camera ref={camera} initialViewState={{ center: [127.0875, 37.9435], zoom: 13.4 }} />
            {line.length > 1 && (
              <GeoJSONSource
                id="track"
                data={{
                  type: 'Feature',
                  properties: {},
                  geometry: { type: 'LineString', coordinates: line },
                }}
              >
                <Layer
                  id="track-outline"
                  type="line"
                  paint={{ 'line-color': c.outline, 'line-width': 11 }}
                />
                <Layer
                  id="track-line"
                  type="line"
                  paint={{ 'line-color': c.walked, 'line-width': 7 }}
                />
              </GeoJSONSource>
            )}
            {last && (
              <GeoJSONSource
                id="here"
                data={{
                  type: 'Feature',
                  properties: {},
                  geometry: { type: 'Point', coordinates: last },
                }}
              >
                <Layer
                  id="here-dot"
                  type="circle"
                  paint={{
                    'circle-color': c.currentLocation,
                    'circle-radius': 8,
                    'circle-stroke-color': c.text,
                    'circle-stroke-width': 3,
                  }}
                />
              </GeoJSONSource>
            )}
          </MapView>
        )}
        <Text style={styles.credit}>© OpenStreetMap</Text>
        {last && (
          <Pressable
            accessibilityRole="button"
            style={styles.here}
            onPress={() => camera.current?.flyTo({ center: last, zoom: 15 })}
          >
            <Text style={styles.hereText}>{text.here}</Text>
          </Pressable>
        )}
      </View>

      {error && <Text style={styles.error}>{`${text.error}: ${error}`}</Text>}
      {noGps && <Text style={styles.note}>{text.gpsLost}</Text>}

      {problems.map((problem) => (
        <View key={problem} style={styles.problem}>
          <Text style={styles.problemText}>{text.problems[problem]}</Text>
          <Pressable
            accessibilityRole="button"
            style={styles.fix}
            onPress={() => run(() => fixProblem(problem))}
          >
            <Text style={styles.fixText}>{text.fix}</Text>
          </Pressable>
        </View>
      ))}

      {session && stats && (
        <View style={styles.stats}>
          <Stat label={text.time} value={duration((session.ended_at ?? now) - session.started_at)} />
          <Stat label={text.points} value={String(stats.count)} />
          <Stat
            label={text.lastPoint}
            value={stats.last_time === null ? '–' : duration(now - stats.last_time)}
          />
          <Stat label={text.maxGap} value={stats.max_gap === null ? '–' : duration(stats.max_gap)} />
          <Stat
            label={text.maxDelay}
            value={stats.max_delay === null ? '–' : duration(stats.max_delay)}
          />
          <Stat
            label={text.accuracy}
            value={stats.last_accuracy === null ? '–' : `${Math.round(stats.last_accuracy)}m`}
          />
          <Stat
            label={text.battery}
            value={`${percent(session.battery_start)} → ${percent(session.battery_end)}`}
          />
        </View>
      )}

      {state === 'interrupted' && <Text style={styles.note}>{text.interrupted}</Text>}
      <View style={styles.buttons}>
        {state !== 'recording' && (
          <Button
            label={state === 'interrupted' ? text.resume : text.start}
            disabled={busy || blocked || snapshot === null}
            onPress={() => begin(state === 'interrupted' ? resumeRecording : startRecording)}
          />
        )}
        {state !== 'idle' && (
          <Button label={text.stop} disabled={busy} onPress={() => run(stopRecording)} />
        )}
      </View>
    </View>
  );
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <View style={styles.stat}>
      <Text style={styles.statValue}>{value}</Text>
      <Text style={styles.statLabel}>{label}</Text>
    </View>
  );
}

function Button(props: { label: string; disabled: boolean; onPress: () => void }) {
  return (
    <Pressable
      accessibilityRole="button"
      disabled={props.disabled}
      style={[styles.button, props.disabled && styles.disabled]}
      onPress={props.onPress}
    >
      <Text style={styles.buttonText}>{props.label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  screen: {
    flex: 1,
    backgroundColor: c.background,
    paddingTop: 48,
    paddingHorizontal: 12,
    paddingBottom: 32,
    gap: 10,
  },
  title: { color: c.text, fontSize: 22, fontWeight: '700' },
  map: { flex: 1, minHeight: 200, borderWidth: 4, borderColor: c.text, overflow: 'hidden' },
  credit: {
    position: 'absolute',
    right: 6,
    bottom: 4,
    color: c.textSecondary,
    fontSize: 12,
  },
  here: {
    position: 'absolute',
    left: 8,
    bottom: 8,
    minHeight: 48,
    paddingHorizontal: 14,
    justifyContent: 'center',
    borderWidth: 2,
    borderRadius: 10,
    borderColor: c.green,
    backgroundColor: c.background,
  },
  hereText: { color: c.text, fontSize: 16 },
  error: { color: c.text, backgroundColor: c.emergency, padding: 10, fontSize: 16 },
  problem: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  note: { color: c.text, fontSize: 16 },
  problemText: { flexShrink: 1, flexGrow: 1, color: c.text, fontSize: 16 },
  fix: {
    minHeight: 48,
    justifyContent: 'center',
    paddingHorizontal: 14,
    borderWidth: 2,
    borderRadius: 10,
    borderColor: c.green,
  },
  fixText: { color: c.text, fontSize: 16, fontWeight: '700' },
  stats: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    borderWidth: 3,
    borderRadius: 10,
    borderColor: c.sectionBorder,
    padding: 8,
  },
  stat: { width: '33%', paddingVertical: 4 },
  statValue: { color: c.text, fontSize: 18, fontWeight: '700' },
  statLabel: { color: c.textSecondary, fontSize: 13 },
  buttons: { flexDirection: 'row', gap: 10 },
  button: {
    flex: 1,
    minHeight: 60,
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: 10,
    backgroundColor: c.button,
  },
  disabled: { opacity: 0.4 },
  buttonText: { color: c.outline, fontSize: 20, fontWeight: '700' },
});
