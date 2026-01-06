import { useState, useEffect, useCallback } from 'react';
import Navbar from './components/Navbar';
import CareerForm from './components/CareerForm';
import GraphView from './components/GraphView';
import SkillGapPanel from './components/SkillGapPanel';
import PathSteps from './components/PathSteps';
import LandingHero from './components/LandingHero';
import { getGraph, getJobs, getSkills, recommendPath } from './api/client';

function App() {
  // State
  const [view, setView] = useState('landing'); // 'landing', 'explore', 'results'
  const [graphData, setGraphData] = useState(null);
  const [jobs, setJobs] = useState([]);
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  
  // Form state
  const [currentRole, setCurrentRole] = useState('');
  const [targetRole, setTargetRole] = useState('');
  const [currentSkills, setCurrentSkills] = useState([]);
  
  // Results state
  const [pathResult, setPathResult] = useState(null);
  const [highlightedPath, setHighlightedPath] = useState([]);
  const [selectedNode, setSelectedNode] = useState(null);

  // Load initial data
  useEffect(() => {
    const loadData = async () => {
      try {
        setLoading(true);
        const [graphRes, jobsRes, skillsRes] = await Promise.all([
          getGraph(),
          getJobs(),
          getSkills()
        ]);
        
        setGraphData(graphRes);
        setJobs(jobsRes.jobs || []);
        setSkills(skillsRes.skills || []);
        setError(null);
      } catch (err) {
        console.error('Failed to load data:', err);
        setError('Failed to connect to the server. Please ensure the backend is running.');
      } finally {
        setLoading(false);
      }
    };
    
    loadData();
  }, []);

  // Handle form submission
  const handleSubmit = useCallback(async (formData) => {
    try {
      setLoading(true);
      setError(null);
      
      const result = await recommendPath(
        formData.currentRole,
        formData.targetRole,
        formData.currentSkills
      );
      
      setPathResult(result);
      setCurrentRole(formData.currentRole);
      setTargetRole(formData.targetRole);
      setCurrentSkills(formData.currentSkills);
      
      // Extract path for highlighting
      if (result.steps) {
        const pathIds = result.steps.map(step => step.job_id);
        setHighlightedPath(pathIds);
      }
      
      setView('results');
    } catch (err) {
      console.error('Path recommendation failed:', err);
      const errorMessage = err.response?.data?.detail?.error || 
                          err.response?.data?.detail || 
                          'Failed to find career path. Please try different roles.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  }, []);

  // Handle node click in graph
  const handleNodeClick = useCallback((node) => {
    setSelectedNode(node);
  }, []);

  // Reset to form
  const handleReset = useCallback(() => {
    setPathResult(null);
    setHighlightedPath([]);
    setSelectedNode(null);
    setError(null);
    setView('explore');
  }, []);

  // Start exploring
  const handleStartExploring = useCallback(() => {
    setView('explore');
  }, []);

  // Back to landing
  const handleBackToLanding = useCallback(() => {
    setView('landing');
    setPathResult(null);
    setHighlightedPath([]);
  }, []);

  return (
    <div className="min-h-screen bg-surface">
      {/* Background effects */}
      <div className="fixed inset-0 bg-mesh-gradient pointer-events-none" />
      <div className="fixed inset-0 bg-grid-pattern pointer-events-none" />
      
      {/* Navbar */}
      <Navbar 
        onLogoClick={handleBackToLanding}
        showBackButton={view !== 'landing'}
        onBack={view === 'results' ? handleReset : handleBackToLanding}
      />
      
      {/* Main content */}
      <main className="relative z-10">
        {/* Landing view */}
        {view === 'landing' && (
          <LandingHero 
            onStartExploring={handleStartExploring}
            stats={graphData?.stats}
            loading={loading}
          />
        )}
        
        {/* Explore view (form + graph) */}
        {view === 'explore' && (
          <div className="container mx-auto px-4 py-8">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              {/* Form panel */}
              <div className="lg:col-span-1">
                <CareerForm
                  jobs={jobs}
                  skills={skills}
                  onSubmit={handleSubmit}
                  loading={loading}
                  error={error}
                />
              </div>
              
              {/* Graph panel */}
              <div className="lg:col-span-2">
                <div className="glass-card p-6 h-[600px]">
                  <h2 className="text-xl font-bold text-dark-100 mb-4">Career Graph</h2>
                  {graphData ? (
                    <GraphView
                      data={graphData}
                      highlightedPath={highlightedPath}
                      onNodeClick={handleNodeClick}
                      selectedNode={selectedNode}
                    />
                  ) : (
                    <div className="flex items-center justify-center h-full text-dark-400">
                      {loading ? (
                        <div className="text-center">
                          <div className="loading-dots text-primary-400">
                            <span></span>
                            <span></span>
                            <span></span>
                          </div>
                          <p className="mt-4">Loading graph data...</p>
                        </div>
                      ) : (
                        <p>Failed to load graph data</p>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          </div>
        )}
        
        {/* Results view */}
        {view === 'results' && pathResult && (
          <div className="container mx-auto px-4 py-8">
            {/* Summary header */}
            <div className="glass-card p-6 mb-8 animate-fade-in">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <h1 className="text-2xl font-bold text-dark-100">
                    Your Career Path
                  </h1>
                  <p className="text-dark-400 mt-1">
                    {currentRole} → {targetRole}
                  </p>
                </div>
                <div className="flex gap-6">
                  <div className="text-center px-4">
                    <div className="text-2xl font-bold text-primary-400">
                      {pathResult.path_summary?.num_transitions || 0}
                    </div>
                    <div className="text-xs text-dark-400">Steps</div>
                  </div>
                  <div className="text-center px-4 border-l border-dark-700">
                    <div className="text-2xl font-bold text-primary-400">
                      {pathResult.path_summary?.estimated_years || 0}
                    </div>
                    <div className="text-xs text-dark-400">Est. Years</div>
                  </div>
                  <div className="text-center px-4 border-l border-dark-700">
                    <div className="text-2xl font-bold text-accent-400">
                      +{pathResult.path_summary?.salary_growth?.growth_percent?.toFixed(0) || 0}%
                    </div>
                    <div className="text-xs text-dark-400">Salary Growth</div>
                  </div>
                </div>
              </div>
            </div>
            
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
              {/* Path steps */}
              <div className="lg:col-span-2 space-y-6">
                <PathSteps 
                  steps={pathResult.steps} 
                  currentSkills={currentSkills}
                />
                
                {/* Graph visualization */}
                <div className="glass-card p-6 h-[500px]">
                  <h2 className="text-xl font-bold text-dark-100 mb-4">Path Visualization</h2>
                  {graphData && (
                    <GraphView
                      data={graphData}
                      highlightedPath={highlightedPath}
                      onNodeClick={handleNodeClick}
                      selectedNode={selectedNode}
                    />
                  )}
                </div>
              </div>
              
              {/* Skill gap panel */}
              <div className="lg:col-span-1">
                <SkillGapPanel
                  skillSummary={pathResult.skill_summary}
                  missingSkills={pathResult.all_missing_skills}
                  currentSkills={currentSkills}
                />
              </div>
            </div>
            
            {/* Action buttons */}
            <div className="flex justify-center gap-4 mt-8">
              <button onClick={handleReset} className="btn-secondary">
                Try Different Path
              </button>
              <button onClick={handleBackToLanding} className="btn-primary">
                Back to Home
              </button>
            </div>
          </div>
        )}
      </main>
      
      {/* Footer */}
      <footer className="relative z-10 py-8 mt-16 border-t border-dark-800">
        <div className="container mx-auto px-4 text-center text-dark-500 text-sm">
          <p>CareerGraph © 2024 • Built with FastAPI, React & NetworkX</p>
        </div>
      </footer>
    </div>
  );
}

export default App;
