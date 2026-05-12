import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  Alert,
  ActivityIndicator,
} from 'react-native';
import * as FileSystem from 'expo-file-system';
import * as Sharing from 'expo-sharing';

export default function DownloadScreen() {
  const [url, setUrl] = useState('');
  const [downloading, setDownloading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [downloads, setDownloads] = useState([]);

  const getFileName = (url) => {
    const parts = url.split('/');
    let fileName = parts[parts.length - 1];
    if (!fileName || fileName.includes('?')) {
      fileName = fileName.split('?')[0] || `document_${Date.now()}`;
    }
    if (!fileName.includes('.')) {
      fileName += '.pdf';
    }
    return fileName;
  };

  const downloadDocument = async () => {
    if (!url.trim()) {
      Alert.alert('Eroare', 'Te rog introdu un link valid');
      return;
    }

    try {
      setDownloading(true);
      setProgress(0);

      const fileName = getFileName(url);
      const fileUri = FileSystem.documentDirectory + fileName;

      const downloadResumable = FileSystem.createDownloadResumable(
        url,
        fileUri,
        {},
        (downloadProgress) => {
          const progressPercent =
            downloadProgress.totalBytesWritten /
            downloadProgress.totalBytesExpectedToWrite;
          setProgress(progressPercent * 100);
        }
      );

      const { uri } = await downloadResumable.downloadAsync();

      const newDownload = {
        id: Date.now().toString(),
        name: fileName,
        uri: uri,
        date: new Date().toLocaleString('ro-RO'),
      };

      setDownloads([newDownload, ...downloads]);
      setUrl('');
      Alert.alert('Succes', `Documentul "${fileName}" a fost descărcat!`);
    } catch (error) {
      Alert.alert('Eroare', 'Nu s-a putut descărca documentul: ' + error.message);
    } finally {
      setDownloading(false);
      setProgress(0);
    }
  };

  const shareDocument = async (uri, name) => {
    try {
      const canShare = await Sharing.isAvailableAsync();
      if (canShare) {
        await Sharing.shareAsync(uri);
      } else {
        Alert.alert('Info', 'Partajarea nu este disponibilă pe acest dispozitiv');
      }
    } catch (error) {
      Alert.alert('Eroare', 'Nu s-a putut partaja documentul');
    }
  };

  const deleteDocument = async (id, uri) => {
    try {
      await FileSystem.deleteAsync(uri);
      setDownloads(downloads.filter((item) => item.id !== id));
      Alert.alert('Succes', 'Document șters');
    } catch (error) {
      Alert.alert('Eroare', 'Nu s-a putut șterge documentul');
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>📥 Descarcă Documente</Text>
      </View>

      <View style={styles.inputContainer}>
        <TextInput
          style={styles.input}
          placeholder="Introdu link-ul documentului..."
          value={url}
          onChangeText={setUrl}
          autoCapitalize="none"
          autoCorrect={false}
          editable={!downloading}
        />
        <TouchableOpacity
          style={[styles.button, downloading && styles.buttonDisabled]}
          onPress={downloadDocument}
          disabled={downloading}
        >
          {downloading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Descarcă</Text>
          )}
        </TouchableOpacity>
      </View>

      {downloading && (
        <View style={styles.progressContainer}>
          <Text style={styles.progressText}>
            Descărcare: {Math.round(progress)}%
          </Text>
          <View style={styles.progressBar}>
            <View style={[styles.progressFill, { width: `${progress}%` }]} />
          </View>
        </View>
      )}

      <View style={styles.listHeader}>
        <Text style={styles.listTitle}>Documente descărcate ({downloads.length})</Text>
      </View>

      <ScrollView style={styles.list}>
        {downloads.length === 0 ? (
          <Text style={styles.emptyText}>
            Nu ai descărcat încă niciun document
          </Text>
        ) : (
          downloads.map((item) => (
            <View key={item.id} style={styles.item}>
              <View style={styles.itemInfo}>
                <Text style={styles.itemName} numberOfLines={1}>
                  📄 {item.name}
                </Text>
                <Text style={styles.itemDate}>{item.date}</Text>
              </View>
              <View style={styles.itemActions}>
                <TouchableOpacity
                  style={styles.actionButton}
                  onPress={() => shareDocument(item.uri, item.name)}
                >
                  <Text style={styles.actionText}>📤</Text>
                </TouchableOpacity>
                <TouchableOpacity
                  style={styles.actionButton}
                  onPress={() => deleteDocument(item.id, item.uri)}
                >
                  <Text style={styles.actionText}>🗑️</Text>
                </TouchableOpacity>
              </View>
            </View>
          ))
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  header: {
    backgroundColor: '#2196F3',
    padding: 20,
    paddingTop: 40,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  inputContainer: {
    padding: 15,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    marginBottom: 10,
  },
  button: {
    backgroundColor: '#2196F3',
    padding: 15,
    borderRadius: 8,
    alignItems: 'center',
  },
  buttonDisabled: {
    backgroundColor: '#ccc',
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  progressContainer: {
    padding: 15,
    backgroundColor: '#fff',
  },
  progressText: {
    fontSize: 14,
    color: '#666',
    marginBottom: 8,
  },
  progressBar: {
    height: 8,
    backgroundColor: '#e0e0e0',
    borderRadius: 4,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#4CAF50',
  },
  listHeader: {
    padding: 15,
    backgroundColor: '#fff',
    borderBottomWidth: 1,
    borderBottomColor: '#e0e0e0',
  },
  listTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  list: {
    flex: 1,
  },
  emptyText: {
    textAlign: 'center',
    color: '#999',
    fontSize: 16,
    marginTop: 40,
  },
  item: {
    flexDirection: 'row',
    backgroundColor: '#fff',
    padding: 15,
    marginHorizontal: 10,
    marginTop: 10,
    borderRadius: 8,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  itemInfo: {
    flex: 1,
  },
  itemName: {
    fontSize: 16,
    fontWeight: '500',
    color: '#333',
    marginBottom: 4,
  },
  itemDate: {
    fontSize: 12,
    color: '#999',
  },
  itemActions: {
    flexDirection: 'row',
    gap: 10,
  },
  actionButton: {
    padding: 8,
  },
  actionText: {
    fontSize: 20,
  },
});
