# JeevanDhara Frontend

A stunning, modern React frontend for the JeevanDhara hackathon project featuring advanced data analytics, machine learning insights, and beautiful UI components.

## ✨ Features

- **Modern UI/UX Design**: Clean, professional interface with smooth animations
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Dark/Light Theme**: Toggle between themes with persistent storage
- **Advanced Data Dashboard**: Interactive tables, charts, and statistics
- **Machine Learning Integration**: Connect to FastAPI backend for analysis
- **File Upload System**: Drag-and-drop CSV upload with validation
- **Real-time Updates**: Live data loading and analysis results
- **Export Functionality**: Download results in multiple formats

## 🚀 Tech Stack

- **React 18** - Modern React with hooks and context
- **Vite** - Fast build tool and dev server
- **TailwindCSS** - Utility-first CSS framework
- **React Router** - Client-side routing
- **Axios** - HTTP client for API calls
- **Heroicons** - Beautiful SVG icons
- **Context API** - State management

## 📦 Installation

1. **Install dependencies**:
   ```bash
   npm install
   ```

2. **Start development server**:
   ```bash
   npm run dev
   ```

3. **Build for production**:
   ```bash
   npm run build
   ```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the frontend directory:
```env
VITE_API_BASE_URL=http://localhost:8000
```

### Backend Connection
The frontend connects to the FastAPI backend running on port 8000. Make sure your backend is running before using the frontend.

## 🎨 Design System

### Color Palette
- **Primary**: Blue (#3B82F6) to Indigo (#6366F1)
- **Success**: Green (#10B981)
- **Warning**: Yellow (#F59E0B)
- **Error**: Red (#EF4444)
- **Neutral**: Gray scale with dark mode support

### Typography
- **Font**: Inter (Google Fonts)
- **Weights**: 300, 400, 500, 600, 700
- **Sizes**: Responsive scale from 12px to 72px

### Spacing
- **Base Unit**: 4px
- **Scale**: 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96, 128

## 📱 Component Structure

```
src/
├── components/
│   ├── ui/                 # Reusable UI components
│   │   ├── LoadingSpinner.jsx
│   │   ├── Toast.jsx
│   │   └── ErrorBoundary.jsx
│   ├── Header.jsx          # Main navigation header
│   ├── Sidebar.jsx         # Collapsible sidebar
│   ├── Dashboard.jsx       # Main dashboard view
│   ├── DataView.jsx        # Data table and exploration
│   ├── Analysis.jsx        # ML analysis results
│   ├── LandingPage.jsx     # Welcome and file upload
│   ├── FileUploader.jsx    # CSV upload component
│   └── StatisticsCards.jsx # Data metrics display
├── contexts/
│   ├── ThemeContext.jsx    # Theme management
│   └── DataContext.jsx     # Data state management
├── App.jsx                 # Main application
└── index.jsx              # Entry point
```

## 🎯 Key Components

### LandingPage
- Beautiful hero section with gradient backgrounds
- Feature highlights and call-to-action buttons
- File upload modal with drag-and-drop support

### Dashboard
- Overview statistics and metrics
- Quick action cards for navigation
- Recent activity and data status

### DataView
- Interactive data table with sorting and filtering
- Search functionality across all columns
- Pagination for large datasets
- Responsive design for mobile devices

### Analysis
- ML model results display
- Interactive charts and visualizations
- Export functionality (JSON, CSV)
- Detailed feature analysis

## 🔄 State Management

The application uses React Context for state management:

- **ThemeContext**: Manages dark/light theme toggle
- **DataContext**: Handles data loading, analysis, and application state

## 📊 API Integration

The frontend communicates with the FastAPI backend:

- **Data Loading**: `GET /data` - Fetch dataset
- **Analysis**: `POST /analyze` - Run ML analysis
- **Error Handling**: Comprehensive error handling with user-friendly messages

## 🎨 Customization

### Adding New Components
1. Create component in `src/components/`
2. Import and use in appropriate parent component
3. Follow naming conventions and styling patterns

### Modifying Styles
- Use Tailwind utility classes
- Add custom CSS in `src/index.css`
- Extend Tailwind config in `tailwind.config.js`

### Adding New Routes
1. Add route in `src/App.jsx`
2. Create corresponding component
3. Update sidebar navigation if needed

## 🚀 Performance Optimizations

- **Lazy Loading**: Components load on demand
- **Memoization**: React.memo for expensive components
- **Virtual Scrolling**: For large datasets (planned)
- **Debounced Search**: Optimized search performance
- **Image Optimization**: Optimized icons and graphics

## 🧪 Testing

```bash
# Run tests (when implemented)
npm test

# Run tests in watch mode
npm test:watch

# Generate coverage report
npm test:coverage
```

## 📦 Build & Deployment

### Development
```bash
npm run dev
# Server runs on http://localhost:5173
```

### Production Build
```bash
npm run build
# Output in dist/ directory
```

### Preview Build
```bash
npm run preview
# Preview production build locally
```

## 🔍 Troubleshooting

### Common Issues

1. **Backend Connection Failed**
   - Ensure backend is running on port 8000
   - Check CORS configuration
   - Verify API endpoints

2. **Styling Issues**
   - Clear browser cache
   - Restart dev server
   - Check Tailwind CSS compilation

3. **Component Not Rendering**
   - Check browser console for errors
   - Verify component imports
   - Check React DevTools

### Debug Mode
Enable debug logging by setting:
```env
VITE_DEBUG=true
```

## 🤝 Contributing

1. Follow the existing code style
2. Add proper error handling
3. Include loading states
4. Test responsive design
5. Update documentation

## 📄 License

This project is part of the JeevanDhara hackathon project.

## 🆘 Support

For issues and questions:
- Check the troubleshooting section
- Review component documentation
- Check browser console for errors
- Verify backend connectivity

---

**Built with ❤️ for JeevanDhara Hackathon**
