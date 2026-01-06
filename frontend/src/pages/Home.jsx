import { useState, useEffect } from 'react';
import LandingHero from '../components/LandingHero';
import { getGraph } from '../api/client';

function Home({ onStartExploring }) {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadStats = async () => {
      try {
        const graphData = await getGraph();
        setStats(graphData.stats);
      } catch (error) {
        console.error('Failed to load stats:', error);
      } finally {
        setLoading(false);
      }
    };
    
    loadStats();
  }, []);

  return (
    <LandingHero 
      onStartExploring={onStartExploring}
      stats={stats}
      loading={loading}
    />
  );
}

export default Home;


