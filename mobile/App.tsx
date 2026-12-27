import { colors, messages } from '@hiking/shared';
import { StatusBar } from 'expo-status-bar';
import { StyleSheet, Text, View } from 'react-native';

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.title}>{messages.ko.app.name}</Text>
      <StatusBar style="light" />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.board.background,
    alignItems: 'center',
    justifyContent: 'center',
  },
  title: {
    color: colors.board.text,
    fontSize: 32,
  },
});
