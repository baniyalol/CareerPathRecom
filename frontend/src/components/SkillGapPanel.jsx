import { useState } from 'react';
import { 
  HiOutlineAcademicCap, 
  HiOutlineClock, 
  HiOutlineExternalLink,
  HiOutlineChevronDown,
  HiOutlineChevronRight,
  HiOutlineCheckCircle,
  HiOutlineLightningBolt
} from 'react-icons/hi';

// Difficulty colors
const DIFFICULTY_COLORS = {
  1: { bg: 'bg-emerald-500/15', text: 'text-emerald-400', label: 'Beginner' },
  2: { bg: 'bg-green-500/15', text: 'text-green-400', label: 'Easy' },
  3: { bg: 'bg-amber-500/15', text: 'text-amber-400', label: 'Intermediate' },
  4: { bg: 'bg-orange-500/15', text: 'text-orange-400', label: 'Advanced' },
  5: { bg: 'bg-red-500/15', text: 'text-red-400', label: 'Expert' },
};

function SkillCard({ skill, isExpanded, onToggle }) {
  const difficultyStyle = DIFFICULTY_COLORS[skill.difficulty] || DIFFICULTY_COLORS[3];
  
  return (
    <div className="border border-dark-700 rounded-xl overflow-hidden transition-all hover:border-dark-600">
      {/* Header */}
      <button
        onClick={onToggle}
        className="w-full px-4 py-3 flex items-center justify-between bg-surface-overlay/50 hover:bg-surface-overlay transition-colors"
      >
        <div className="flex items-center gap-3">
          <div className={`w-2 h-2 rounded-full ${difficultyStyle.bg.replace('/15', '')}`} />
          <span className="font-medium text-dark-100">{skill.name}</span>
        </div>
        <div className="flex items-center gap-3">
          <span className={`text-xs px-2 py-0.5 rounded-full ${difficultyStyle.bg} ${difficultyStyle.text}`}>
            {difficultyStyle.label}
          </span>
          <span className="text-xs text-dark-400 flex items-center gap-1">
            <HiOutlineClock className="w-3 h-3" />
            {skill.learning_hours}h
          </span>
          {isExpanded ? (
            <HiOutlineChevronDown className="w-4 h-4 text-dark-400" />
          ) : (
            <HiOutlineChevronRight className="w-4 h-4 text-dark-400" />
          )}
        </div>
      </button>
      
      {/* Expanded content */}
      {isExpanded && (
        <div className="px-4 py-3 border-t border-dark-700 animate-slide-down">
          <div className="text-xs text-dark-400 mb-2">Category: {skill.category}</div>
          
          {skill.resources && skill.resources.length > 0 && (
            <div>
              <div className="text-xs font-medium text-dark-300 mb-2">Learning Resources:</div>
              <div className="space-y-2">
                {skill.resources.map((resource, idx) => (
                  <a
                    key={idx}
                    href={resource.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-2 text-sm text-primary-400 hover:text-primary-300 transition-colors"
                  >
                    <HiOutlineExternalLink className="w-3 h-3" />
                    {resource.name}
                  </a>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function SkillGapPanel({ skillSummary, missingSkills, currentSkills }) {
  const [expandedSkills, setExpandedSkills] = useState(new Set());
  const [showAllSkills, setShowAllSkills] = useState(false);

  const toggleSkill = (skillName) => {
    const newExpanded = new Set(expandedSkills);
    if (newExpanded.has(skillName)) {
      newExpanded.delete(skillName);
    } else {
      newExpanded.add(skillName);
    }
    setExpandedSkills(newExpanded);
  };

  // Display limited skills initially
  const displayedSkills = showAllSkills 
    ? missingSkills 
    : missingSkills?.slice(0, 5);

  const quickWins = missingSkills?.filter(s => s.learning_hours <= 50) || [];

  return (
    <div className="space-y-6">
      {/* Summary card */}
      <div className="glass-card p-6 animate-fade-in">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-10 h-10 rounded-xl bg-accent-500/15 border border-accent-500/20 flex items-center justify-center">
            <HiOutlineAcademicCap className="w-5 h-5 text-accent-400" />
          </div>
          <div>
            <h2 className="text-xl font-bold text-dark-100">Skill Analysis</h2>
            <p className="text-sm text-dark-400">Your learning roadmap</p>
          </div>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="p-4 rounded-xl bg-surface-overlay/50 border border-dark-700">
            <div className="text-2xl font-bold text-dark-100">
              {skillSummary?.current_skills_count || currentSkills?.length || 0}
            </div>
            <div className="text-xs text-dark-400">Skills You Have</div>
          </div>
          <div className="p-4 rounded-xl bg-surface-overlay/50 border border-dark-700">
            <div className="text-2xl font-bold text-primary-400">
              {skillSummary?.total_unique_skills_needed || missingSkills?.length || 0}
            </div>
            <div className="text-xs text-dark-400">Skills to Learn</div>
          </div>
        </div>

        {/* Learning time estimate */}
        {skillSummary?.total_learning_hours > 0 && (
          <div className="p-4 rounded-xl bg-primary-500/10 border border-primary-500/20">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-sm text-dark-300">Estimated Learning Time</div>
                <div className="text-2xl font-bold text-primary-400">
                  {skillSummary.total_learning_hours} hours
                </div>
              </div>
              <div className="text-right">
                <div className="text-xs text-dark-400">
                  ~{skillSummary.weeks_part_time} weeks (part-time)
                </div>
                <div className="text-xs text-dark-400">
                  ~{skillSummary.weeks_full_time} weeks (full-time)
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Quick wins */}
      {quickWins.length > 0 && (
        <div className="glass-card p-6 animate-fade-in" style={{ animationDelay: '0.1s' }}>
          <div className="flex items-center gap-2 mb-4">
            <HiOutlineLightningBolt className="w-5 h-5 text-accent-400" />
            <h3 className="text-lg font-semibold text-dark-100">Quick Wins</h3>
            <span className="text-xs text-dark-400">(≤50 hours)</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {quickWins.slice(0, 6).map(skill => (
              <span key={skill.name} className="chip-success">
                {skill.name}
                <span className="ml-1 text-xs opacity-70">{skill.learning_hours}h</span>
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Your current skills */}
      {currentSkills && currentSkills.length > 0 && (
        <div className="glass-card p-6 animate-fade-in" style={{ animationDelay: '0.15s' }}>
          <div className="flex items-center gap-2 mb-4">
            <HiOutlineCheckCircle className="w-5 h-5 text-emerald-400" />
            <h3 className="text-lg font-semibold text-dark-100">Your Skills</h3>
          </div>
          <div className="flex flex-wrap gap-2">
            {currentSkills.map(skill => (
              <span key={skill} className="chip">
                {skill}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Missing skills list */}
      {missingSkills && missingSkills.length > 0 && (
        <div className="glass-card p-6 animate-fade-in" style={{ animationDelay: '0.2s' }}>
          <h3 className="text-lg font-semibold text-dark-100 mb-4">
            Skills to Develop
          </h3>
          
          <div className="space-y-2">
            {displayedSkills.map(skill => (
              <SkillCard
                key={skill.name}
                skill={skill}
                isExpanded={expandedSkills.has(skill.name)}
                onToggle={() => toggleSkill(skill.name)}
              />
            ))}
          </div>

          {/* Show more/less button */}
          {missingSkills.length > 5 && (
            <button
              onClick={() => setShowAllSkills(!showAllSkills)}
              className="w-full mt-4 py-2 text-sm text-primary-400 hover:text-primary-300 transition-colors"
            >
              {showAllSkills 
                ? 'Show Less' 
                : `Show ${missingSkills.length - 5} More Skills`}
            </button>
          )}
        </div>
      )}

      {/* Learning tips */}
      <div className="glass-card p-6 animate-fade-in" style={{ animationDelay: '0.25s' }}>
        <h3 className="text-lg font-semibold text-dark-100 mb-4">💡 Learning Tips</h3>
        <ul className="text-sm text-dark-400 space-y-2">
          <li>• Start with quick wins to build momentum</li>
          <li>• Focus on skills needed for your next transition</li>
          <li>• Practice skills on real projects when possible</li>
          <li>• Consider online certifications for key skills</li>
        </ul>
      </div>
    </div>
  );
}

export default SkillGapPanel;
