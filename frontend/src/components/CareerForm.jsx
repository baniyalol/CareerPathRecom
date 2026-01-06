import { useState, useMemo } from 'react';
import Select from 'react-select';
import { HiOutlineSearch, HiOutlineExclamationCircle } from 'react-icons/hi';

// Custom styles for react-select - updated for emerald theme
const selectStyles = {
  control: (base, state) => ({
    ...base,
    backgroundColor: 'rgba(26, 39, 68, 0.5)',
    borderColor: state.isFocused ? '#10b981' : 'rgba(71, 85, 105, 1)',
    borderRadius: '0.75rem',
    padding: '0.25rem',
    boxShadow: state.isFocused ? '0 0 0 2px rgba(16, 185, 129, 0.2)' : 'none',
    '&:hover': {
      borderColor: state.isFocused ? '#10b981' : 'rgba(100, 116, 139, 1)',
    },
  }),
  menu: (base) => ({
    ...base,
    backgroundColor: 'rgba(12, 18, 34, 0.98)',
    backdropFilter: 'blur(12px)',
    border: '1px solid rgba(71, 85, 105, 0.5)',
    borderRadius: '0.75rem',
    overflow: 'hidden',
  }),
  menuList: (base) => ({
    ...base,
    padding: '0.5rem',
  }),
  option: (base, state) => ({
    ...base,
    backgroundColor: state.isFocused ? 'rgba(16, 185, 129, 0.15)' : 'transparent',
    color: state.isSelected ? '#10b981' : '#e2e8f0',
    borderRadius: '0.5rem',
    padding: '0.75rem 1rem',
    cursor: 'pointer',
    '&:active': {
      backgroundColor: 'rgba(16, 185, 129, 0.25)',
    },
  }),
  singleValue: (base) => ({
    ...base,
    color: '#f1f5f9',
  }),
  input: (base) => ({
    ...base,
    color: '#f1f5f9',
  }),
  placeholder: (base) => ({
    ...base,
    color: '#64748b',
  }),
  multiValue: (base) => ({
    ...base,
    backgroundColor: 'rgba(16, 185, 129, 0.15)',
    borderRadius: '0.5rem',
  }),
  multiValueLabel: (base) => ({
    ...base,
    color: '#6ee7b7',
    padding: '0.25rem 0.5rem',
  }),
  multiValueRemove: (base) => ({
    ...base,
    color: '#6ee7b7',
    borderRadius: '0 0.5rem 0.5rem 0',
    '&:hover': {
      backgroundColor: 'rgba(239, 68, 68, 0.3)',
      color: '#fca5a5',
    },
  }),
  indicatorSeparator: () => ({
    display: 'none',
  }),
  dropdownIndicator: (base) => ({
    ...base,
    color: '#64748b',
    '&:hover': {
      color: '#94a3b8',
    },
  }),
  clearIndicator: (base) => ({
    ...base,
    color: '#64748b',
    '&:hover': {
      color: '#f87171',
    },
  }),
};

function CareerForm({ jobs, skills, onSubmit, loading, error }) {
  const [currentRole, setCurrentRole] = useState(null);
  const [targetRole, setTargetRole] = useState(null);
  const [selectedSkills, setSelectedSkills] = useState([]);

  // Convert jobs to select options
  const jobOptions = useMemo(() => {
    return jobs.map(job => ({
      value: job.title,
      label: job.title,
      department: job.department,
      level: job.level,
    }));
  }, [jobs]);

  // Convert skills to select options
  const skillOptions = useMemo(() => {
    return skills.map(skill => ({
      value: skill,
      label: skill,
    }));
  }, [skills]);

  // Group jobs by department
  const groupedJobOptions = useMemo(() => {
    const departments = [...new Set(jobs.map(j => j.department))];
    return departments.map(dept => ({
      label: dept,
      options: jobOptions.filter(j => j.department === dept),
    }));
  }, [jobs, jobOptions]);

  // Custom option renderer for jobs
  const formatJobOption = ({ label, department, level }) => (
    <div className="flex items-center justify-between">
      <span>{label}</span>
      <span className="text-xs text-dark-400 ml-2">L{level}</span>
    </div>
  );

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!currentRole || !targetRole) return;

    onSubmit({
      currentRole: currentRole.value,
      targetRole: targetRole.value,
      currentSkills: selectedSkills.map(s => s.value),
    });
  };

  const isValid = currentRole && targetRole && currentRole.value !== targetRole.value;

  return (
    <div className="glass-card p-6 animate-fade-in">
      <div className="flex items-center gap-3 mb-6">
        <div className="w-10 h-10 rounded-xl bg-primary-500/15 border border-primary-500/20 flex items-center justify-center">
          <HiOutlineSearch className="w-5 h-5 text-primary-400" />
        </div>
        <div>
          <h2 className="text-xl font-bold text-dark-100">Find Your Path</h2>
          <p className="text-sm text-dark-400">Enter your career details</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Current Role */}
        <div>
          <label className="label-text">Current Role</label>
          <Select
            value={currentRole}
            onChange={setCurrentRole}
            options={groupedJobOptions}
            formatOptionLabel={formatJobOption}
            styles={selectStyles}
            placeholder="Select your current position..."
            isClearable
            isSearchable
            classNamePrefix="select"
          />
        </div>

        {/* Target Role */}
        <div>
          <label className="label-text">Target Role</label>
          <Select
            value={targetRole}
            onChange={setTargetRole}
            options={groupedJobOptions}
            formatOptionLabel={formatJobOption}
            styles={selectStyles}
            placeholder="Select your dream position..."
            isClearable
            isSearchable
            classNamePrefix="select"
          />
          {currentRole && targetRole && currentRole.value === targetRole.value && (
            <p className="text-amber-400 text-sm mt-2 flex items-center gap-1">
              <HiOutlineExclamationCircle className="w-4 h-4" />
              Please select a different target role
            </p>
          )}
        </div>

        {/* Current Skills */}
        <div>
          <label className="label-text">
            Your Current Skills 
            <span className="text-dark-500 font-normal ml-1">(optional)</span>
          </label>
          <Select
            value={selectedSkills}
            onChange={setSelectedSkills}
            options={skillOptions}
            styles={selectStyles}
            placeholder="Select skills you already have..."
            isMulti
            isClearable
            isSearchable
            classNamePrefix="select"
          />
          <p className="text-xs text-dark-500 mt-2">
            Adding your skills helps us identify gaps more accurately
          </p>
        </div>

        {/* Error message */}
        {error && (
          <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-sm animate-scale-in">
            <div className="flex items-start gap-2">
              <HiOutlineExclamationCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-medium">Error finding path</p>
                <p className="text-red-400 mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        {/* Submit button */}
        <button
          type="submit"
          disabled={!isValid || loading}
          className="btn-primary w-full flex items-center justify-center gap-2"
        >
          {loading ? (
            <>
              <div className="loading-dots">
                <span></span>
                <span></span>
                <span></span>
              </div>
              Finding optimal path...
            </>
          ) : (
            <>
              Find Career Path
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
              </svg>
            </>
          )}
        </button>
      </form>

      {/* Quick tips */}
      <div className="mt-6 pt-6 border-t border-dark-700">
        <h3 className="text-sm font-medium text-dark-300 mb-3">💡 Tips</h3>
        <ul className="text-xs text-dark-400 space-y-2">
          <li>• Try paths within the same department first</li>
          <li>• Cross-department transitions may require more steps</li>
          <li>• Adding your skills improves recommendations</li>
        </ul>
      </div>
    </div>
  );
}

export default CareerForm;
