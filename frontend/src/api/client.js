/**
 * API Client for CareerGraph Backend
 */

import axios from 'axios';

// API base URL - defaults to localhost for development
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with defaults
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 second timeout
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`[API] ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('[API] Request error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('[API] Response error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

/**
 * Health check
 */
export const checkHealth = async () => {
  const response = await api.get('/health');
  return response.data;
};

/**
 * Get full graph data for visualization
 */
export const getGraph = async () => {
  const response = await api.get('/graph');
  return response.data;
};

/**
 * Recommend career path with skill gap analysis
 * @param {string} currentRole - Current job title
 * @param {string} targetRole - Target job title
 * @param {string[]} currentSkills - List of current skills
 */
export const recommendPath = async (currentRole, targetRole, currentSkills = []) => {
  const response = await api.post('/recommend-path', {
    current_role: currentRole,
    target_role: targetRole,
    current_skills: currentSkills,
  });
  return response.data;
};

/**
 * Find path between two job IDs
 * @param {string} sourceId - Source job ID
 * @param {string} targetId - Target job ID
 */
export const findPathById = async (sourceId, targetId) => {
  const response = await api.get(`/path/${sourceId}/${targetId}`);
  return response.data;
};

/**
 * Find multiple paths between two jobs
 * @param {string} sourceId - Source job ID
 * @param {string} targetId - Target job ID
 * @param {number} k - Number of paths to find
 */
export const findMultiplePaths = async (sourceId, targetId, k = 3) => {
  const response = await api.get(`/paths/${sourceId}/${targetId}?k=${k}`);
  return response.data;
};

/**
 * Analyze skill gaps for a target role
 * @param {string} currentRole - Current job title
 * @param {string} targetRole - Target job title
 * @param {string[]} currentSkills - List of current skills
 */
export const analyzeSkillGaps = async (currentRole, targetRole, currentSkills = []) => {
  const response = await api.post('/skill-gaps', {
    current_role: currentRole,
    target_role: targetRole,
    current_skills: currentSkills,
  });
  return response.data;
};

/**
 * Generate learning path for skills
 * @param {string[]} skills - List of skill names
 */
export const generateLearningPath = async (skills) => {
  const response = await api.post('/learning-path', { skills });
  return response.data;
};

/**
 * Get all jobs
 * @param {string} department - Optional department filter
 */
export const getJobs = async (department = null) => {
  const params = department ? { department } : {};
  const response = await api.get('/jobs', { params });
  return response.data;
};

/**
 * Get job details by ID
 * @param {string} jobId - Job ID
 */
export const getJob = async (jobId) => {
  const response = await api.get(`/jobs/${jobId}`);
  return response.data;
};

/**
 * Get next career steps from a job
 * @param {string} jobId - Job ID
 */
export const getNextPositions = async (jobId) => {
  const response = await api.get(`/jobs/${jobId}/next`);
  return response.data;
};

/**
 * Get previous positions leading to a job
 * @param {string} jobId - Job ID
 */
export const getPreviousPositions = async (jobId) => {
  const response = await api.get(`/jobs/${jobId}/previous`);
  return response.data;
};

/**
 * Get all skills
 */
export const getSkills = async () => {
  const response = await api.get('/skills');
  return response.data;
};

/**
 * Get skill details
 * @param {string} skillName - Skill name
 */
export const getSkill = async (skillName) => {
  const response = await api.get(`/skills/${encodeURIComponent(skillName)}`);
  return response.data;
};

/**
 * Get skills by category
 * @param {string} category - Category name
 */
export const getSkillsByCategory = async (category) => {
  const response = await api.get(`/skills/category/${encodeURIComponent(category)}`);
  return response.data;
};

/**
 * Get all skill categories
 */
export const getCategories = async () => {
  const response = await api.get('/categories');
  return response.data;
};

/**
 * Search jobs
 * @param {string} query - Search query
 */
export const searchJobs = async (query) => {
  const response = await api.get('/search/jobs', { params: { q: query } });
  return response.data;
};

/**
 * Search skills
 * @param {string} query - Search query
 */
export const searchSkills = async (query) => {
  const response = await api.get('/search/skills', { params: { q: query } });
  return response.data;
};

export default api;


