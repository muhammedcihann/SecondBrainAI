import React, { useState, useEffect, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  KeyboardAvoidingView,
  Platform,
  ActivityIndicator,
  TouchableOpacity,
  Modal,
  FlatList,
} from 'react-native';
import { GiftedChat, IMessage, InputToolbar, Bubble, Send } from 'react-native-gifted-chat';
import { Ionicons } from '@expo/vector-icons';
import { API_URL } from '../../utils/config';
import axios from 'axios';

interface Folder {
  _id: string;
  name: string;
}

export default function ChatScreen() {
  const [messages, setMessages] = useState<IMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const [folders, setFolders] = useState<Folder[]>([]);
  const [selectedFolder, setSelectedFolder] = useState<Folder | null>(null);
  const [showFolderModal, setShowFolderModal] = useState(false);

  useEffect(() => {
    loadFolders();
    setMessages([
      {
        _id: 1,
        text: 'Merhaba! Size nasıl yardımcı olabilirim? Dökümanlarınız hakkında sorular sorabilirsiniz.',
        createdAt: new Date(),
        user: {
          _id: 2,
          name: 'RAG Assistant',
        },
      },
    ]);
  }, []);

  const loadFolders = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/folders`);
      setFolders(response.data);
    } catch (error) {
      console.error('Error loading folders:', error);
    }
  };

  const onSend = useCallback(async (newMessages: IMessage[] = []) => {
    const userMessage = newMessages[0];
    setMessages((previousMessages) => GiftedChat.append(previousMessages, newMessages));
    setLoading(true);

    try {
      const response = await axios.post(`${API_URL}/api/chat`, {
        query: userMessage.text,
        folder_id: selectedFolder?._id || null,
      });

      const botMessage: IMessage = {
        _id: Math.random().toString(),
        text: response.data.response,
        createdAt: new Date(),
        user: {
          _id: 2,
          name: 'RAG Assistant',
        },
      };

      setMessages((previousMessages) => GiftedChat.append(previousMessages, [botMessage]));
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: IMessage = {
        _id: Math.random().toString(),
        text: 'Üzgünüm, bir hata oluştu. Lütfen tekrar deneyin.',
        createdAt: new Date(),
        user: {
          _id: 2,
          name: 'RAG Assistant',
        },
      };
      setMessages((previousMessages) => GiftedChat.append(previousMessages, [errorMessage]));
    } finally {
      setLoading(false);
    }
  }, [selectedFolder]);

  const renderInputToolbar = (props: any) => (
    <InputToolbar
      {...props}
      containerStyle={styles.inputToolbar}
      primaryStyle={{ alignItems: 'center' }}
    />
  );

  const renderBubble = (props: any) => (
    <Bubble
      {...props}
      wrapperStyle={{
        right: {
          backgroundColor: '#007AFF',
        },
        left: {
          backgroundColor: '#2C2C2E',
        },
      }}
      textStyle={{
        right: {
          color: '#fff',
        },
        left: {
          color: '#fff',
        },
      }}
    />
  );

  const renderSend = (props: any) => (
    <Send {...props}>
      <View style={styles.sendButton}>
        <Ionicons name="send" size={24} color="#007AFF" />
      </View>
    </Send>
  );

  const renderFolderItem = ({ item }: { item: Folder }) => (
    <TouchableOpacity
      style={[
        styles.folderItem,
        selectedFolder?._id === item._id && styles.folderItemSelected,
      ]}
      onPress={() => {
        setSelectedFolder(item);
        setShowFolderModal(false);
      }}
    >
      <Ionicons name="folder" size={24} color="#007AFF" />
      <Text style={styles.folderItemText}>{item.name}</Text>
      {selectedFolder?._id === item._id && (
        <Ionicons name="checkmark" size={24} color="#007AFF" />
      )}
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>AI Sohbet</Text>
        <TouchableOpacity
          style={styles.filterButton}
          onPress={() => setShowFolderModal(true)}
        >
          <Ionicons name="filter" size={24} color="#007AFF" />
          {selectedFolder && <View style={styles.filterDot} />}
        </TouchableOpacity>
      </View>

      {selectedFolder && (
        <View style={styles.selectedFolderBanner}>
          <Text style={styles.bannerText}>
            Sadece "{selectedFolder.name}" klasöründe arama yapılıyor
          </Text>
          <TouchableOpacity onPress={() => setSelectedFolder(null)}>
            <Ionicons name="close" size={20} color="#fff" />
          </TouchableOpacity>
        </View>
      )}

      <KeyboardAvoidingView
        style={{ flex: 1 }}
        behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
        keyboardVerticalOffset={90}
      >
        <GiftedChat
          messages={messages}
          onSend={(messages) => onSend(messages)}
          user={{
            _id: 1,
          }}
          renderInputToolbar={renderInputToolbar}
          renderBubble={renderBubble}
          renderSend={renderSend}
          placeholder="Mesajınızı yazın..."
          alwaysShowSend
          scrollToBottom
          renderLoading={() => <ActivityIndicator size="large" color="#007AFF" />}
          isTyping={loading}
        />
      </KeyboardAvoidingView>

      <Modal
        visible={showFolderModal}
        animationType="slide"
        transparent
        onRequestClose={() => setShowFolderModal(false)}
      >
        <View style={styles.modalContainer}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Klasör Seç</Text>
              <TouchableOpacity onPress={() => setShowFolderModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            <TouchableOpacity
              style={[
                styles.folderItem,
                !selectedFolder && styles.folderItemSelected,
              ]}
              onPress={() => {
                setSelectedFolder(null);
                setShowFolderModal(false);
              }}
            >
              <Ionicons name="apps" size={24} color="#007AFF" />
              <Text style={styles.folderItemText}>Tüm Klasörler</Text>
              {!selectedFolder && <Ionicons name="checkmark" size={24} color="#007AFF" />}
            </TouchableOpacity>

            <FlatList
              data={folders}
              renderItem={renderFolderItem}
              keyExtractor={(item) => item._id}
              contentContainerStyle={{ padding: 16 }}
            />
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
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
  filterButton: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#1C1C1E',
    justifyContent: 'center',
    alignItems: 'center',
  },
  filterDot: {
    position: 'absolute',
    top: 8,
    right: 8,
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#FF3B30',
  },
  selectedFolderBanner: {
    backgroundColor: '#007AFF',
    padding: 12,
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  bannerText: {
    color: '#fff',
    fontSize: 14,
    flex: 1,
  },
  inputToolbar: {
    backgroundColor: '#1C1C1E',
    borderTopColor: '#2C2C2E',
    paddingTop: 8,
  },
  sendButton: {
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 10,
    marginBottom: 5,
  },
  modalContainer: {
    flex: 1,
    justifyContent: 'flex-end',
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
  },
  modalContent: {
    backgroundColor: '#1C1C1E',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '70%',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#2C2C2E',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  folderItem: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    gap: 12,
    backgroundColor: '#2C2C2E',
    borderRadius: 8,
    marginBottom: 8,
  },
  folderItemSelected: {
    borderWidth: 2,
    borderColor: '#007AFF',
  },
  folderItemText: {
    fontSize: 16,
    color: '#fff',
    flex: 1,
  },
});