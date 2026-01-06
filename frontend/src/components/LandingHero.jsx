import { HiOutlineSparkles, HiOutlineLightningBolt, HiOutlineChartBar, HiOutlineAcademicCap } from 'react-icons/hi';

function LandingHero({ onStartExploring, stats, loading }) {
  const features = [
    {
      icon: HiOutlineSparkles,
      title: 'Graph-Powered',
      description: 'Advanced graph algorithms find optimal career transitions'
    },
    {
      icon: HiOutlineLightningBolt,
      title: 'Instant Insights',
      description: 'Real-time path analysis and skill gap identification'
    },
    {
      icon: HiOutlineChartBar,
      title: 'Data-Driven',
      description: 'Recommendations based on industry transition patterns'
    },
    {
      icon: HiOutlineAcademicCap,
      title: 'Learning Paths',
      description: 'Curated resources for every skill you need to develop'
    }
  ];

  return (
    <div className="min-h-[calc(100vh-64px)] flex flex-col">
      {/* Hero section */}
      <section className="flex-1 flex items-center justify-center py-20 px-4">
        <div className="max-w-5xl mx-auto text-center">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-primary-500/10 border border-primary-500/20 mb-8 animate-fade-in">
            <span className="w-2 h-2 rounded-full bg-primary-400 animate-pulse-soft" />
            <span className="text-sm text-primary-300">Powered by Graph Algorithms</span>
          </div>
          
          {/* Main heading */}
          <h1 className="text-5xl md:text-7xl font-bold mb-6 animate-slide-up">
            <span className="text-dark-100">Navigate Your</span>
            <br />
            <span className="gradient-text">Career Path</span>
          </h1>
          
          {/* Subtitle */}
          <p className="text-xl text-dark-400 max-w-2xl mx-auto mb-12 animate-slide-up" style={{ animationDelay: '0.1s' }}>
            Discover optimal career transitions, identify skill gaps, and get personalized 
            learning recommendations — all powered by intelligent graph analysis.
          </p>
          
          {/* CTA buttons */}
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 mb-16 animate-slide-up" style={{ animationDelay: '0.2s' }}>
            <button
              onClick={onStartExploring}
              className="btn-primary text-lg px-8 py-4 flex items-center gap-2"
              disabled={loading}
            >
              {loading ? (
                <>
                  <div className="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  Loading...
                </>
              ) : (
                <>
                  Start Exploring
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                  </svg>
                </>
              )}
            </button>
            <a
              href="#features"
              className="btn-secondary text-lg px-8 py-4"
            >
              Learn More
            </a>
          </div>
          
          {/* Stats */}
          {stats && (
            <div className="grid grid-cols-3 gap-8 max-w-lg mx-auto animate-fade-in" style={{ animationDelay: '0.3s' }}>
              <div className="stat-card">
                <div className="stat-value">{stats.total_jobs}</div>
                <div className="stat-label">Career Positions</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{stats.total_transitions}</div>
                <div className="stat-label">Career Paths</div>
              </div>
              <div className="stat-card">
                <div className="stat-value">{stats.departments?.length || 0}</div>
                <div className="stat-label">Departments</div>
              </div>
            </div>
          )}
        </div>
      </section>
      
      {/* Features section */}
      <section id="features" className="py-20 px-4 border-t border-dark-800">
        <div className="max-w-6xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-dark-100 mb-4">
            How It Works
          </h2>
          <p className="text-dark-400 text-center max-w-2xl mx-auto mb-12">
            CareerGraph uses advanced graph algorithms to model career progressions 
            and find the most efficient path to your dream role.
          </p>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <div
                key={feature.title}
                className="glass-card-hover p-6 animate-slide-up"
                style={{ animationDelay: `${index * 0.1}s` }}
              >
                <div className="w-12 h-12 rounded-xl bg-primary-500/15 border border-primary-500/20 flex items-center justify-center mb-4">
                  <feature.icon className="w-6 h-6 text-primary-400" />
                </div>
                <h3 className="text-lg font-semibold text-dark-100 mb-2">
                  {feature.title}
                </h3>
                <p className="text-dark-400 text-sm">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>
      
      {/* How it works steps */}
      <section className="py-20 px-4">
        <div className="max-w-4xl mx-auto">
          <h2 className="text-3xl font-bold text-center text-dark-100 mb-12">
            Three Simple Steps
          </h2>
          
          <div className="space-y-8">
            {[
              {
                step: 1,
                title: 'Enter Your Current Role',
                description: 'Tell us where you are in your career journey and what skills you currently possess.'
              },
              {
                step: 2,
                title: 'Set Your Target',
                description: 'Choose your dream role — we\'ll find the optimal path using graph algorithms.'
              },
              {
                step: 3,
                title: 'Get Your Roadmap',
                description: 'Receive a detailed career path with skill gaps identified and learning resources provided.'
              }
            ].map((item, index) => (
              <div
                key={item.step}
                className="flex items-start gap-6 animate-slide-up"
                style={{ animationDelay: `${index * 0.15}s` }}
              >
                <div className="flex-shrink-0 w-12 h-12 rounded-full bg-gradient-to-br from-primary-500 to-primary-600 flex items-center justify-center text-white font-bold text-lg shadow-glow">
                  {item.step}
                </div>
                <div>
                  <h3 className="text-xl font-semibold text-dark-100 mb-2">
                    {item.title}
                  </h3>
                  <p className="text-dark-400">
                    {item.description}
                  </p>
                </div>
              </div>
            ))}
          </div>
          
          {/* Final CTA */}
          <div className="text-center mt-12">
            <button
              onClick={onStartExploring}
              className="btn-primary text-lg px-8 py-4"
              disabled={loading}
            >
              Start Your Journey
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}

export default LandingHero;
