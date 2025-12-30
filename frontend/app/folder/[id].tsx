import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  RefreshControl,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useRouter, useLocalSearchParams } from 'expo-router';
import * as DocumentPicker from 'expo-document-picker';
import * as ImagePicker from 'expo-image-picker';
import { API_URL } from '../../utils/config';
import axios from 'axios';

interface FileItem {
  _id: string;
  name: string;
  file_type: string;
  created_at: string;
  content_preview: string;
}

export default function FolderDetailScreen() {
  const router = useRouter();
  const { id } = useLocalSearchParams();
  const [files, setFiles] = useState<FileItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [uploading, setUploading] = useState(false);

  const loadFiles = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/files?folder_id=${id}`);
      setFiles(response.data);
    } catch (error) {
      console.error('Error loading files:', error);
      Alert.alert('Hata', 'Dosyalar yüklenemedi');
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadFiles();
  }, [id]);

  const handlePickDocument = async () => {
    try {
      const result = await DocumentPicker.getDocumentAsync({
        type: ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'],
        copyToCacheDirectory: true,
      });

      if (!result.canceled && result.assets[0]) {
        await uploadFile(result.assets[0]);
      }
    } catch (error) {
      console.error('Error picking document:', error);
      Alert.alert('Hata', 'Dosya seçilemedi');
    }
  };

  const handlePickImage = async () => {
    try {
      const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (!permission.granted) {
        Alert.alert('İzin Gerekli', 'Fotoğraf kütüphanesine erişim izni gereklidir');
        return;
      }

      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        quality: 0.8,
      });

      if (!result.canceled && result.assets[0]) {
        await uploadFile(result.assets[0]);
      }
    } catch (error) {
      console.error('Error picking image:', error);
      Alert.alert('Hata', 'Görsel seçilemedi');
    }
  };

  const handleTakePhoto = async () => {
    try {
      const permission = await ImagePicker.requestCameraPermissionsAsync();
      if (!permission.granted) {
        Alert.alert('İzin Gerekli', 'Kamera erişim izni gereklidir');
        return;
      }

      const result = await ImagePicker.launchCameraAsync({
        quality: 0.8,
      });

      if (!result.canceled && result.assets[0]) {
        await uploadFile(result.assets[0]);
      }
    } catch (error) {
      console.error('Error taking photo:', error);
      Alert.alert('Hata', 'Fotoğraf çekilemedi');
    }
  };

  const uploadFile = async (file: any) => {
    setUploading(true);
    try {
      const formData = new FormData();
      
      const fileToUpload: any = {
        uri: file.uri,
        type: file.mimeType || 'application/octet-stream',
        name: file.name || `file_${Date.now()}`,
      };
      
      formData.append('file', fileToUpload);
      formData.append('folder_id', id as string);

      await axios.post(`${API_URL}/api/files/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      Alert.alert('Başarılı', 'Dosya yüklendi ve işlendi');
      loadFiles();
    } catch (error) {
      console.error('Error uploading file:', error);
      Alert.alert('Hata', 'Dosya yüklenemedi');
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteFile = (fileId: string, fileName: string) => {
    Alert.alert(
      'Dosyayı Sil',
      `"${fileName}" dosyasını silmek istediğinize emin misiniz?`,
      [
        { text: 'İptal', style: 'cancel' },
        {
          text: 'Sil',
          style: 'destructive',
          onPress: async () => {
            try {
              await axios.delete(`${API_URL}/api/files/${fileId}`);
              loadFiles();
            } catch (error) {
              console.error('Error deleting file:', error);
              Alert.alert('Hata', 'Dosya silinemedi');
            }
          },
        },
      ]
    );
  };

  const showUploadOptions = () => {
    Alert.alert(
      'Dosya Yükle',
      'Yükleme yöntemi seçin',
      [
        { text: 'Döküman Seç', onPress: handlePickDocument },
        { text: 'Galeri', onPress: handlePickImage },
        { text: 'Fotoğraf Çek', onPress: handleTakePhoto },
        { text: 'İptal', style: 'cancel' },
      ],
      { cancelable: true }
    );
  };

  const getFileIcon = (fileType: string) => {
    switch (fileType.toLowerCase()) {
      case 'pdf':
        return 'document-text';
      case 'doc':
      case 'docx':
        return 'document';
      case 'txt':
        return 'reader';
      case 'jpg':
      case 'jpeg':
      case 'png':
        return 'image';
      default:
        return 'file-tray-full';
    }
  };

  const renderFile = ({ item }: { item: FileItem }) => (
    <View style={styles.fileCard}>
      <View style={styles.fileInfo}>
        <Ionicons name={getFileIcon(item.file_type) as any} size={32} color="#007AFF" />
        <View style={styles.fileText}>
          <Text style={styles.fileName}>{item.name}</Text>
          <Text style={styles.fileType}>{item.file_type.toUpperCase()}</Text>
          <Text style={styles.filePreview} numberOfLines={2}>
            {item.content_preview}
          </Text>
        </View>
      </View>
      <TouchableOpacity
        onPress={() => handleDeleteFile(item._id, item.name)}
        style={styles.deleteButton}
      >
        <Ionicons name="trash-outline" size={24} color="#FF3B30" />
      </TouchableOpacity>
    </View>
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
        <TouchableOpacity onPress={() => router.back()} style={styles.backButton}>
          <Ionicons name="arrow-back" size={28} color="#007AFF" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>Dosyalar</Text>
        <TouchableOpacity
          style={styles.addButton}
          onPress={showUploadOptions}
          disabled={uploading}
        >
          {uploading ? (
            <ActivityIndicator size="small" color="#fff" />
          ) : (
            <Ionicons name="add" size={28} color="#fff" />
          )}
        </TouchableOpacity>
      </View>

      <FlatList
        data={files}
        renderItem={renderFile}
        keyExtractor={(item) => item._id}
        contentContainerStyle={styles.listContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={loadFiles} tintColor="#007AFF" />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="document-outline" size={64} color="#8E8E93" />
            <Text style={styles.emptyText}>Henüz dosya yok</Text>
            <Text style={styles.emptySubtext}>+ butonuna basarak dosya yükleyin</Text>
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
    paddingTop: 60,
    borderBottomWidth: 1,
    borderBottomColor: '#2C2C2E',
  },
  backButton: {
    width: 44,
    height: 44,
    justifyContent: 'center',
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    flex: 1,
    textAlign: 'center',
  },
  addButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#007AFF',
    justifyContent: 'center',
    alignItems: 'center',
  },
  listContent: {
    padding: 16,
  },
  fileCard: {
    backgroundColor: '#1C1C1E',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
  },
  fileInfo: {
    flexDirection: 'row',
    flex: 1,
    gap: 12,
  },
  fileText: {
    flex: 1,
  },
  fileName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  fileType: {
    fontSize: 12,
    color: '#007AFF',
    marginBottom: 4,
  },
  filePreview: {
    fontSize: 14,
    color: '#8E8E93',
    marginTop: 4,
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