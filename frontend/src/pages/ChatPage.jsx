import { useState, useEffect, useRef } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import axios from 'axios';
import styles from '../styles/ChatPage.module.css';

const API_BASE = 'http://localhost:8000';

function ChatPage() {
  const navigate = useNavigate();
  const { chatId } = useParams();
  
  const [chats, setChats] = useState([]);
  const [currentChat, setCurrentChat] = useState(null);
  const [messages, setMessages] = useState([]);
  const [prompt, setPrompt] = useState('');
  const [loading, setLoading] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  
  const textareaRef = useRef(null);
  const messagesEndRef = useRef(null);

  // Load chats on mount
  useEffect(() => {
    loadChats();
  }, []);

  // Load specific chat when chatId changes
  useEffect(() => {
    if (chatId) {
      loadChat(parseInt(chatId));
    } else {
      setCurrentChat(null);
      setMessages([]);
    }
  }, [chatId]);

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const loadChats = async () => {
    try {
      const response = await axios.get(`${API_BASE}/chats`);
      setChats(response.data);
    } catch (error) {
      console.error('Error loading chats:', error);
    }
  };

  const loadChat = async (id) => {
    try {
      const response = await axios.get(`${API_BASE}/chats/${id}`);
      setCurrentChat(response.data);
      setMessages(response.data.messages || []);
    } catch (error) {
      console.error('Error loading chat:', error);
    }
  };

  const createNewChat = async () => {
    try {
      const response = await axios.post(`${API_BASE}/chats`, {
        title: 'New Chat'
      });
      await loadChats();
      navigate(`/chat/${response.data.id}`);
    } catch (error) {
      console.error('Error creating chat:', error);
    }
  };

  const deleteChat = async (id, e) => {
    e.stopPropagation();
    if (!confirm('Delete this chat?')) return;
    
    try {
      await axios.delete(`${API_BASE}/chats/${id}`);
      await loadChats();
      if (currentChat?.id === id) {
        navigate('/chat');
      }
    } catch (error) {
      console.error('Error deleting chat:', error);
    }
  };

  const handleInputChange = (e) => {
    setPrompt(e.target.value);
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      textarea.style.height = `${Math.min(textarea.scrollHeight, 150)}px`;
    }
  };

  const generateImage = async () => {
    if (!prompt.trim()) return;

    let activeChatId = currentChat?.id;

    // Create new chat if none exists
    if (!activeChatId) {
      try {
        const response = await axios.post(`${API_BASE}/chats`, {
          title: prompt.slice(0, 50)
        });
        activeChatId = response.data.id;
        await loadChats();
        navigate(`/chat/${activeChatId}`);
      } catch (error) {
        console.error('Error creating chat:', error);
        return;
      }
    }

    setLoading(true);
    
    // Add user message to UI immediately
    const userMessage = {
      role: 'user',
      content: prompt,
      created_at: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMessage]);
    setPrompt('');

    try {
      const response = await axios.post(`${API_BASE}/generate`, {
        prompt: userMessage.content,
        chat_id: activeChatId
      });

      // Add assistant message with image
      const assistantMessage = {
        role: 'assistant',
        content: 'Generated image',
        image_data: response.data.image,
        created_at: new Date().toISOString()
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      await loadChats(); // Refresh chat list
    } catch (error) {
      console.error('Error generating image:', error);
      alert('Failed to generate image. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      generateImage();
    }
  };

  const downloadImage = (imageData) => {
    const link = document.createElement('a');
    link.href = `data:image/png;base64,${imageData}`;
    link.download = `craft-${Date.now()}.png`;
    link.click();
  };

  return (
    <div className={styles.container}>
      {/* Sidebar */}
      <aside className={`${styles.sidebar} ${!sidebarOpen ? styles.sidebarClosed : ''}`}>
        <div className={styles.sidebarHeader}>
          <div className={styles.logo}>
            <span>🎨 IndianCrafts.AI</span>
          </div>
          <button 
            className={styles.iconButton}
            onClick={() => setSidebarOpen(false)}
          >
            ✕
          </button>
        </div>

        <button className={styles.newChatButton} onClick={createNewChat}>
          ➕ New Chat
        </button>

        <div className={styles.chatList}>
          {chats.map((chat) => (
            <div
              key={chat.id}
              className={`${styles.chatItem} ${
                currentChat?.id === chat.id ? styles.chatItemActive : ''
              }`}
              onClick={() => navigate(`/chat/${chat.id}`)}
            >
              <span className={styles.chatIcon}>💬</span>
              <span className={styles.chatTitle}>{chat.title}</span>
              <button
                className={styles.deleteButton}
                onClick={(e) => deleteChat(chat.id, e)}
              >
                🗑️
              </button>
            </div>
          ))}
        </div>

        <div className={styles.sidebarFooter}>
          <button 
            className={styles.homeButton}
            onClick={() => navigate('/')}
          >
            🏠 Back to Home
          </button>
        </div>
      </aside>

      {/* Main Chat Area */}
      <main className={styles.main}>
        <header className={styles.mainHeader}>
          {!sidebarOpen && (
            <button
              className={styles.iconButton}
              onClick={() => setSidebarOpen(true)}
            >
              ☰
            </button>
          )}
          <h1 className={styles.mainTitle}>
            {currentChat?.title || 'Indian Crafts Generator'}
          </h1>
        </header>

        <div className={styles.messagesContainer}>
          {messages.length === 0 ? (
            <div className={styles.emptyState}>
              <h2>Start Creating Beautiful Craft Designs</h2>
              <p>Try: &quot;Generate a Gond art with peacock motifs&quot; or &quot;Create Madhubani style with floral patterns&quot;</p>
            </div>
          ) : (
            <div className={styles.messages}>
              {messages.map((message, index) => (
                <div
                  key={index}
                  className={`${styles.message} ${
                    message.role === 'user' ? styles.userMessage : styles.assistantMessage
                  }`}
                >
                  <div className={styles.messageContent}>
                    {message.role === 'user' ? (
                      <p>{message.content}</p>
                    ) : (
                      <>
                        {message.image_data && (
                          <div className={styles.imageContainer}>
                            <img
                              src={`data:image/png;base64,${message.image_data}`}
                              alt="Generated craft"
                              className={styles.generatedImage}
                            />
                            <button
                              className={styles.downloadButton}
                              onClick={() => downloadImage(message.image_data)}
                            >
                              ⬇️ Download
                            </button>
                          </div>
                        )}
                      </>
                    )}
                  </div>
                </div>
              ))}
              {loading && (
                <div className={`${styles.message} ${styles.assistantMessage}`}>
                  <div className={styles.loadingMessage}>
                    <span className={styles.spinner}>⏳</span>
                    <span>Generating your craft design...</span>
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
          )}
        </div>

        <div className={styles.inputContainer}>
          <div className={styles.inputWrapper}>
            <textarea
              ref={textareaRef}
              className={styles.input}
              placeholder="Describe the Indian craft design you want to generate..."
              value={prompt}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              rows={1}
              disabled={loading}
            />
            <button
              className={styles.sendButton}
              onClick={generateImage}
              disabled={loading || !prompt.trim()}
            >
              {loading ? '⏳' : '➤'}
            </button>
          </div>
          <p className={styles.inputHint}>
            Press Enter to send, Shift+Enter for new line
          </p>
        </div>
      </main>
    </div>
  );
}

export default ChatPage;
