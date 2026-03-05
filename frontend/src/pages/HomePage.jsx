import { useNavigate } from 'react-router-dom';
import styles from '../styles/HomePage.module.css';

function HomePage() {
  const navigate = useNavigate();

  const features = [
    {
      title: "Authentic Designs",
      description: "Curated collection of traditional Indian craft patterns"
    },
    {
      title: "RAG-Powered Generation",
      description: "AI retrieval system for culturally accurate results"
    },
    {
      title: "Research-Grade Quality",
      description: "Conference-worthy image generation technology"
    }
  ];

  const crafts = ['Gond', 'Madhubani', 'Warli', 'Paithani', 'Kalamkari', 'Ajrakh', 
                  'Bandhani', 'Patachitra', 'Chikankari', 'Kantha'];

  return (
    <div className={styles.container}>
      <div className={styles.background}>
        <div className={styles.gradient1}></div>
        <div className={styles.gradient2}></div>
      </div>

      <div className={styles.content}>
        <header className={styles.header}>
          <div className={styles.logo}>
            <span>The Motif Lab</span>
          </div>
        </header>

        <main className={styles.main}>
          <div className={styles.hero}>
            <h1 className={styles.title}>
              Generate Authentic
              <span className={styles.highlight}> Indian Craft Designs</span>
            </h1>
            <p className={styles.subtitle}>
              AI-powered generation with RAG technology.
              Create culturally accurate Gond, Madhubani, Warli, Paithani, and more.
            </p>
            
            <div className={styles.cta}>
              <button 
                className={styles.primaryButton}
                onClick={() => navigate('/chat')}
              >
                Start Creating →
              </button>
            </div>
          </div>

          <div className={styles.features}>
            {features.map((feature, index) => (
              <div key={index} className={styles.featureCard}>
                <h3 className={styles.featureTitle}>{feature.title}</h3>
                <p className={styles.featureDescription}>{feature.description}</p>
              </div>
            ))}
          </div>

          <div className={styles.crafts}>
            <h2 className={styles.craftsTitle}>Supported Craft Styles</h2>
            <div className={styles.craftTags}>
              {crafts.map((craft) => (
                <span key={craft} className={styles.craftTag}>{craft}</span>
              ))}
            </div>
          </div>
        </main>

        <footer className={styles.footer}>
          <p>Research Project - The Motif Lab</p>
        </footer>
      </div>
    </div>
  );
}

export default HomePage;
