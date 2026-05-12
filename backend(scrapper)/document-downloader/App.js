import React from 'react';
import { SafeAreaView, StyleSheet } from 'react-native';
import DownloadScreen from './screens/DownloadScreen';

export default function App() {
  return (
    <SafeAreaView style={styles.container}>
      <DownloadScreen />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
});
