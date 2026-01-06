import { useState } from 'react';
import { 
  HiOutlineChevronDown, 
  HiOutlineChevronRight,
  HiOutlineBriefcase,
  HiOutlineCurrencyDollar,
  HiOutlineClock,
  HiOutlineCheckCircle,
  HiOutlineExclamationCircle,
  HiOutlineArrowRight
} from 'react-icons/hi';

function StepCard({ step, isFirst, isLast, isExpanded, onToggle, currentSkills }) {
  const transition = step.transition;
  
  // Calculate skill match for this step
  const requiredSkills = transition?.required_skills || [];
  const currentSkillsLower = new Set((currentSkills || []).map(s => s.toLowerCase()));
  
  const matchingSkills = requiredSkills.filter(s => 
    currentSkillsLower.has(s.toLowerCase())
  );
  const missingSkills = requiredSkills.filter(s => 
    !currentSkillsLower.has(s.toLowerCase())
  );
  
  const matchPercent = requiredSkills.length > 0 
    ? Math.round((matchingSkills.length / requiredSkills.length) * 100)
    : 100;

  // Get status color
  const getStatusColor = () => {
    if (isFirst) return 'bg-primary-500';
    if (matchPercent >= 80) return 'bg-emerald-500';
    if (matchPercent >= 50) return 'bg-amber-500';
    return 'bg-orange-500';
  };

  return (
    <div className={`relative ${!isLast ? 'path-connector' : ''}`}>
      <div 
        className={`glass-card overflow-hidden transition-all ${
          isExpanded ? 'ring-1 ring-primary-500/50' : ''
        }`}
      >
        {/* Header */}
        <button
          onClick={onToggle}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-surface-overlay/50 transition-colors"
        >
          <div className="flex items-center gap-4">
            {/* Step indicator */}
            <div className="relative">
              <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${
                isFirst 
                  ? 'bg-gradient-to-br from-primary-500 to-primary-600' 
                  : 'bg-surface-overlay border border-dark-600'
              }`}>
                {isFirst ? (
                  <HiOutlineCheckCircle className="w-6 h-6 text-white" />
                ) : (
                  <span className="text-lg font-bold text-dark-200">{step.step}</span>
                )}
              </div>
              {!isFirst && (
                <div className={`absolute -top-1 -right-1 w-4 h-4 rounded-full ${getStatusColor()}`} />
              )}
            </div>
            
            {/* Job info */}
            <div className="text-left">
              <div className="text-lg font-semibold text-dark-100">
                {step.title}
              </div>
              <div className="flex items-center gap-3 text-sm text-dark-400">
                <span className="flex items-center gap-1">
                  <HiOutlineBriefcase className="w-4 h-4" />
                  {step.department}
                </span>
                <span>Level {step.level}</span>
                {step.avg_salary > 0 && (
                  <span className="flex items-center gap-1 text-accent-400">
                    <HiOutlineCurrencyDollar className="w-4 h-4" />
                    ${step.avg_salary.toLocaleString()}
                  </span>
                )}
              </div>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Transition info badge */}
            {transition && (
              <div className="text-right mr-4">
                <div className="text-xs text-dark-400">
                  {Math.round(transition.probability * 100)}% probability
                </div>
                <div className="text-sm text-dark-300 flex items-center gap-1 justify-end">
                  <HiOutlineClock className="w-4 h-4" />
                  ~{transition.years_typical} years
                </div>
              </div>
            )}
            
            {isExpanded ? (
              <HiOutlineChevronDown className="w-5 h-5 text-dark-400" />
            ) : (
              <HiOutlineChevronRight className="w-5 h-5 text-dark-400" />
            )}
          </div>
        </button>
        
        {/* Expanded content */}
        {isExpanded && (
          <div className="px-6 pb-4 border-t border-dark-700 animate-slide-down">
            <div className="pt-4 grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Description */}
              {step.description && (
                <div className="md:col-span-2">
                  <div className="text-sm text-dark-400">{step.description}</div>
                </div>
              )}
              
              {/* Transition details */}
              {transition && (
                <>
                  {/* Required skills */}
                  <div>
                    <h4 className="text-sm font-medium text-dark-300 mb-3 flex items-center gap-2">
                      Required Skills
                      <span className={`text-xs px-2 py-0.5 rounded-full ${
                        matchPercent >= 80 ? 'bg-emerald-500/15 text-emerald-400' :
                        matchPercent >= 50 ? 'bg-amber-500/15 text-amber-400' :
                        'bg-orange-500/15 text-orange-400'
                      }`}>
                        {matchPercent}% match
                      </span>
                    </h4>
                    
                    <div className="space-y-2">
                      {matchingSkills.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {matchingSkills.map(skill => (
                            <span key={skill} className="chip-success text-xs">
                              <HiOutlineCheckCircle className="w-3 h-3 mr-1" />
                              {skill}
                            </span>
                          ))}
                        </div>
                      )}
                      
                      {missingSkills.length > 0 && (
                        <div className="flex flex-wrap gap-2">
                          {missingSkills.map(skill => (
                            <span key={skill} className="chip-warning text-xs">
                              <HiOutlineExclamationCircle className="w-3 h-3 mr-1" />
                              {skill}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                  
                  {/* Transition stats */}
                  <div>
                    <h4 className="text-sm font-medium text-dark-300 mb-3">
                      Transition Details
                    </h4>
                    <div className="grid grid-cols-2 gap-3">
                      <div className="p-3 rounded-lg bg-surface-overlay/50 border border-dark-700">
                        <div className="text-xs text-dark-400">Success Rate</div>
                        <div className="text-lg font-semibold text-dark-100">
                          {Math.round(transition.probability * 100)}%
                        </div>
                      </div>
                      <div className="p-3 rounded-lg bg-surface-overlay/50 border border-dark-700">
                        <div className="text-xs text-dark-400">Typical Duration</div>
                        <div className="text-lg font-semibold text-dark-100">
                          {transition.years_typical} year{transition.years_typical !== 1 ? 's' : ''}
                        </div>
                      </div>
                    </div>
                  </div>
                </>
              )}
              
              {/* Current position indicator */}
              {isFirst && (
                <div className="md:col-span-2">
                  <div className="p-4 rounded-xl bg-primary-500/10 border border-primary-500/20">
                    <div className="flex items-center gap-2 text-primary-300">
                      <HiOutlineCheckCircle className="w-5 h-5" />
                      <span className="font-medium">You are here</span>
                    </div>
                    <p className="text-sm text-dark-400 mt-1">
                      This is your current position. Your journey starts from here.
                    </p>
                  </div>
                </div>
              )}
            </div>
          </div>
        )}
      </div>
      
      {/* Connector arrow */}
      {!isLast && (
        <div className="flex justify-center py-2">
          <div className="w-8 h-8 rounded-full bg-surface-overlay border border-dark-600 flex items-center justify-center">
            <HiOutlineArrowRight className="w-4 h-4 text-primary-400 rotate-90" />
          </div>
        </div>
      )}
    </div>
  );
}

function PathSteps({ steps, currentSkills }) {
  const [expandedSteps, setExpandedSteps] = useState(new Set([1, 2])); // Expand first two by default

  const toggleStep = (stepNum) => {
    const newExpanded = new Set(expandedSteps);
    if (newExpanded.has(stepNum)) {
      newExpanded.delete(stepNum);
    } else {
      newExpanded.add(stepNum);
    }
    setExpandedSteps(newExpanded);
  };

  if (!steps || steps.length === 0) {
    return (
      <div className="glass-card p-8 text-center text-dark-400">
        <p>No path steps available</p>
      </div>
    );
  }

  return (
    <div className="space-y-0">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-bold text-dark-100">Career Path Steps</h2>
        <div className="flex gap-2">
          <button
            onClick={() => setExpandedSteps(new Set(steps.map(s => s.step)))}
            className="text-xs text-primary-400 hover:text-primary-300 transition-colors"
          >
            Expand All
          </button>
          <span className="text-dark-600">|</span>
          <button
            onClick={() => setExpandedSteps(new Set())}
            className="text-xs text-primary-400 hover:text-primary-300 transition-colors"
          >
            Collapse All
          </button>
        </div>
      </div>
      
      <div className="space-y-0">
        {steps.map((step, index) => (
          <StepCard
            key={step.job_id}
            step={step}
            isFirst={index === 0}
            isLast={index === steps.length - 1}
            isExpanded={expandedSteps.has(step.step)}
            onToggle={() => toggleStep(step.step)}
            currentSkills={currentSkills}
          />
        ))}
      </div>
    </div>
  );
}

export default PathSteps;
