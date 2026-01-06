# CareerGraph Frontend

React-based frontend for the Career Path Recommendation System.

## 🏗️ Architecture

```
frontend/
├── src/
│   ├── api/
│   │   └── client.js        # API client (axios)
│   ├── components/
│   │   ├── Navbar.jsx       # Navigation bar
│   │   ├── LandingHero.jsx  # Landing page hero section
│   │   ├── CareerForm.jsx   # Career input form
│   │   ├── GraphView.jsx    # Graph visualization
│   │   ├── SkillGapPanel.jsx # Skill gap analysis panel
│   │   └── PathSteps.jsx    # Path steps display
│   ├── pages/
│   │   └── Home.jsx         # Home page
│   ├── styles/
│   │   └── index.css        # Global styles (Tailwind)
│   ├── App.jsx              # Main app component
│   └── main.jsx             # Entry point
├── public/
├── package.json
├── tailwind.config.js
├── vite.config.js
└── postcss.config.js
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- npm or yarn

### Installation

```bash
# Install dependencies
npm install
```

### Development

```bash
# Start development server (runs on port 3001)
npm run dev
```

The frontend will be available at http://localhost:3001

### Production Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| React 18 | UI framework |
| Vite | Build tool & dev server |
| Tailwind CSS | Styling |
| react-force-graph-2d | Graph visualization |
| react-select | Enhanced select inputs |
| axios | HTTP client |
| react-icons | Icon library |

## 🎨 Design System

### Colors

The app uses a custom dark theme with cyan/magenta accent colors:

- **Primary**: Cyan (#0ea5e9)
- **Accent**: Magenta (#d946ef)
- **Background**: Dark slate (#0f172a)

### Components

Key reusable classes defined in `index.css`:

- `.glass-card` - Frosted glass card effect
- `.btn-primary` - Primary action button
- `.btn-secondary` - Secondary action button
- `.gradient-text` - Gradient text effect
- `.chip` - Tag/pill component

## 📁 Component Overview

### GraphView
Interactive force-directed graph visualization using `react-force-graph-2d`.

Features:
- Department-based node colors
- Path highlighting
- Hover tooltips
- Zoom/pan controls
- Responsive sizing

### CareerForm
Form for inputting career details using `react-select` for enhanced dropdowns.

Features:
- Job selection grouped by department
- Multi-select skills input
- Form validation
- Loading states

### SkillGapPanel
Displays skill gap analysis results.

Features:
- Skills summary stats
- Quick wins section
- Expandable skill cards
- Learning resources links

### PathSteps
Displays career path as step-by-step cards.

Features:
- Skill match percentage
- Transition probability
- Expandable step details
- Visual path connector

## 🔧 Configuration

### Environment Variables

Create `.env.local` for local overrides:

```env
VITE_API_URL=http://localhost:8000
```

### Tailwind Configuration

Custom theme extensions in `tailwind.config.js`:
- Custom color palette
- Animation keyframes
- Glass morphism utilities

## 🧪 Testing

```bash
# Run linting
npm run lint
```

## 📝 License

MIT License


