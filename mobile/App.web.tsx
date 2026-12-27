import { colors, messages } from '@hiking/shared';
import { StyleSheet, Text, View } from 'react-native';

/** Brauzerda GPS yozuvi va oflayn xarita yo'q: ular faqat telefonda sinaladi. */
export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>{messages.ko.app.name}</Text>
      <Text style={styles.note}>{messages.ko.track.phoneOnly}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.board.background,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
  },
  title: { color: colors.board.text, fontSize: 32 },
  note: { color: colors.board.textSecondary, fontSize: 18 },
});
