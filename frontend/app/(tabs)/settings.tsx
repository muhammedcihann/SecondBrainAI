import React from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Linking } from 'react-native';
import { Ionicons } from '@expo/vector-icons';

export default function SettingsScreen() {
  const handleOpenGithub = () => {
    Linking.openURL('https://github.com');
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Ayarlar</Text>
      </View>

      <ScrollView style={styles.content}>
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Uygulama Hakkında</Text>
          
          <View style={styles.card}>
            <View style={styles.infoRow}>
              <Text style={styles.label}>Versiyon</Text>
              <Text style={styles.value}>1.0.0</Text>
            </View>
            <View style={styles.infoRow}>
              <Text style={styles.label}>Model</Text>
              <Text style={styles.value}>Gemini 1.5 Pro</Text>
            </View>
            <View style={styles.infoRow}>
              <Text style={styles.label}>Veritabanı</Text>
              <Text style={styles.value}>MongoDB</Text>
            </View>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Özellikler</Text>
          
          <View style={styles.card}>
            <View style={styles.featureRow}>
              <Ionicons name="document-text" size={24} color="#007AFF" />
              <Text style={styles.featureText}>PDF, DOCX, TXT desteği</Text>
            </View>
            <View style={styles.featureRow}>
              <Ionicons name="image" size={24} color="#007AFF" />
              <Text style={styles.featureText}>Görsel OCR (Gemini Vision)</Text>
            </View>
            <View style={styles.featureRow}>
              <Ionicons name="search" size={24} color="#007AFF" />
              <Text style={styles.featureText}>Semantic Search</Text>
            </View>
            <View style={styles.featureRow}>
              <Ionicons name="chatbubbles" size={24} color="#007AFF" />
              <Text style={styles.featureText}>AI-Powered Chat</Text>
            </View>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Bilgi</Text>
          
          <TouchableOpacity style={styles.card} onPress={handleOpenGithub}>
            <View style={styles.linkRow}>
              <Ionicons name="logo-github" size={24} color="#fff" />
              <Text style={styles.linkText}>GitHub'da Görüntüle</Text>
              <Ionicons name="chevron-forward" size={24} color="#8E8E93" />
            </View>
          </TouchableOpacity>
        </View>

        <View style={styles.section}>
          <Text style={styles.instructionsTitle}>Nasıl Kullanılır?</Text>
          <View style={styles.card}>
            <Text style={styles.instructionText}>1. "Klasörler" sekmesinden yeni klasör oluşturun</Text>
            <Text style={styles.instructionText}>2. Klasöre tıklayıp dosya yükleyin (PDF, DOCX, TXT, Resim)</Text>
            <Text style={styles.instructionText}>3. "Sohbet" sekmesine geçin</Text>
            <Text style={styles.instructionText}>4. Filtre butonuyla klasör seçin (opsiyonel)</Text>
            <Text style={styles.instructionText}>5. Dökümanlarınız hakkında sorular sorun!</Text>
          </View>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  header: {
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#2C2C2E',
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  content: {
    flex: 1,
  },
  section: {
    padding: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 12,
  },
  card: {
    backgroundColor: '#1C1C1E',
    borderRadius: 12,
    padding: 16,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#2C2C2E',
  },
  label: {
    fontSize: 16,
    color: '#8E8E93',
  },
  value: {
    fontSize: 16,
    color: '#fff',
    fontWeight: '500',
  },
  featureRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 12,
    gap: 12,
  },
  featureText: {
    fontSize: 16,
    color: '#fff',
  },
  linkRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  linkText: {
    fontSize: 16,
    color: '#fff',
    flex: 1,
  },
  instructionsTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 12,
  },
  instructionText: {
    fontSize: 15,
    color: '#E5E5EA',
    marginBottom: 12,
    lineHeight: 22,
  },
});