import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  TextInput,
  Alert,
  ActivityIndicator,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useRouter } from 'expo-router';
import { API_URL } from '../../utils/config';
import axios from 'axios';

interface Folder {
  _id: string;
  name: string;
  created_at: string;
}

export default function FoldersScreen() {
  const router = useRouter();
  const [folders, setFolders] = useState<Folder[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [showInput, setShowInput] = useState(false);
  const [newFolderName, setNewFolderName] = useState('');

  const loadFolders = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/folders`);
      setFolders(response.data);
    } catch (error) {
      console.error('Error loading folders:', error);
      Alert.alert('Hata', 'Klasörler yüklenemedi');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadFolders();
  }, []);

  const handleCreateFolder = async () => {
    if (!newFolderName.trim()) {
      Alert.alert('Uyarı', 'Klasör adı girmelisiniz');
      return;
    }

    try {
      await axios.post(`${API_URL}/api/folders`, { name: newFolderName });
      setNewFolderName('');
      setShowInput(false);
      loadFolders();
    } catch (error) {
      console.error('Error creating folder:', error);
      Alert.alert('Hata', 'Klasör oluşturulamadı');
    }
  };

  const handleDeleteFolder = (folderId: string, folderName: string) => {
    Alert.alert(
      'Klasörü Sil',
      `"${folderName}" klasörünü silmek istediğinize emin misiniz? Tüm dosyalar silinecek.`,
      [
        { text: 'İptal', style: 'cancel' },
        {
          text: 'Sil',
          style: 'destructive',
          onPress: async () => {
            try {
              await axios.delete(`${API_URL}/api/folders/${folderId}`);
              loadFolders();
            } catch (error) {
              console.error('Error deleting folder:', error);
              Alert.alert('Hata', 'Klasör silinemedi');
            }
          },
        },
      ]
    );
  };

  const renderFolder = ({ item }: { item: Folder }) => (
    <TouchableOpacity
      style={styles.folderCard}
      onPress={() => router.push(`/folder/${item._id}`)}
    >
      <View style={styles.folderInfo}>
        <Ionicons name="folder" size={40} color="#007AFF" />
        <View style={styles.folderText}>
          <Text style={styles.folderName}>{item.name}</Text>
          <Text style={styles.folderDate}>
            {new Date(item.created_at).toLocaleDateString('tr-TR')}
          </Text>
        </View>
      </View>
      <TouchableOpacity
        onPress={() => handleDeleteFolder(item._id, item.name)}
        style={styles.deleteButton}
      >
        <Ionicons name="trash-outline" size={24} color="#FF3B30" />
      </TouchableOpacity>
    </TouchableOpacity>
  );

  if (loading) {
    return (
      <View style={styles.centerContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Klasörlerim</Text>
        <TouchableOpacity
          style={styles.addButton}
          onPress={() => setShowInput(!showInput)}
        >
          <Ionicons name="add" size={28} color="#fff" />
        </TouchableOpacity>
      </View>

      {showInput && (
        <View style={styles.inputContainer}>
          <TextInput
            style={styles.input}
            placeholder="Klasör adı..."
            placeholderTextColor="#8E8E93"
            value={newFolderName}
            onChangeText={setNewFolderName}
            autoFocus
          />
          <TouchableOpacity style={styles.createButton} onPress={handleCreateFolder}>
            <Text style={styles.createButtonText}>Oluştur</Text>
          </TouchableOpacity>
        </View>
      )}

      <FlatList
        data={folders}
        renderItem={renderFolder}
        keyExtractor={(item) => item._id}
        contentContainerStyle={styles.listContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={loadFolders} tintColor="#007AFF" />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="folder-open-outline" size={64} color="#8E8E93" />
            <Text style={styles.emptyText}>Henüz klasör yok</Text>
            <Text style={styles.emptySubtext}>+ butonuna basarak klasör oluşturun</Text>
          </View>
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#000',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#2C2C2E',
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  addButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#007AFF',
    justifyContent: 'center',
    alignItems: 'center',
  },
  inputContainer: {
    flexDirection: 'row',
    padding: 16,
    gap: 8,
  },
  input: {
    flex: 1,
    backgroundColor: '#1C1C1E',
    borderRadius: 8,
    padding: 12,
    color: '#fff',
    fontSize: 16,
  },
  createButton: {
    backgroundColor: '#007AFF',
    borderRadius: 8,
    paddingHorizontal: 20,
    justifyContent: 'center',
  },
  createButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  listContent: {
    padding: 16,
  },
  folderCard: {
    backgroundColor: '#1C1C1E',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  folderInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  folderText: {
    marginLeft: 12,
    flex: 1,
  },
  folderName: {
    fontSize: 18,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  folderDate: {
    fontSize: 14,
    color: '#8E8E93',
  },
  deleteButton: {
    padding: 8,
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingTop: 100,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: '600',
    color: '#8E8E93',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#636366',
    marginTop: 8,
  },
});