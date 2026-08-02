# TBD - Future Features & Enhancements

## Current Status (2026-08-02)

**Version is stable and ready for use.** Next priority: **set up hosting so Madhu can access it remotely** (currently requires ngrok tunnel or local network).

Options to explore:
- Deploy to a VPS (DigitalOcean, Linode, etc.)
- Use PythonAnywhere or Render (free tier)
- Self-host on a Raspberry Pi or always-on machine

---

## Planned Features

### 1. User Authentication & Management

**Status:** ✅ PARTIALLY IMPLEMENTED

**Description:** User authentication system with local login/signup. Users can create multiple projects and manage yarn inventory. Google Sign-In integration pending.

**Completed Features:**
- Local user authentication with username and password
- Password hashing using werkzeug security
- User session management with Flask sessions (persistent for 30 days)
- User preferences system (dark mode toggle stored in database)
- Multi-user support with user_id isolation
- Login/signup pages with form validation
- User credentials and preferences tables in unified database
- Automatic dark mode preference initialization on signup
- Dark mode preference restoration on login
- Logout functionality

**Completed Database Schema:**
- `user_credentials` table:
  - `user_id` (INTEGER PRIMARY KEY AUTOINCREMENT)
  - `username` (TEXT NOT NULL UNIQUE)
  - `password` (TEXT NOT NULL)

- `user_preferences` table:
  - `user_id` (INTEGER PRIMARY KEY)
  - `dark_mode` (INTEGER NOT NULL DEFAULT 0 CHECK (dark_mode IN (0,1)))
  - Foreign key reference to user_credentials

**Completed Implementation Steps:**
1. ✅ Set up Flask sessions with persistent storage
2. ✅ Create login/signup pages
3. ✅ Add password hashing and verification
4. ✅ Create user authentication middleware
5. ✅ Link yarns, projects, and inventory to user_id for multi-user support
6. ✅ Implement user preference management
7. ✅ Add dark mode preference synchronization

**User-Specific Features Implemented:**
- Users can create and manage multiple projects (project_id scoped per user)
- Users can create and view yarns (with created_by field and user inventory via dye_lot tracking)
- Users can view global yarns + their own created yarns
- Projects are isolated per user (user_id, project_id composite key)
- Inventory is user-specific with dye_lot tracking

**Pending Features:**

1. **Google OAuth 2.0 Integration:**
   - Set up Google API credentials
   - Implement `google-auth-oauthlib` integration
   - Add Google Sign-In button to auth page
   - Auto-create user preferences on first Google login
   - Map Google user ID to local user account
   - Handle email-based user identification

2. **Google Verification (Email):**
   - Add email verification on signup
   - Email confirmation flow before account activation
   - Password reset via email
   - Email-based account recovery

3. **Supplies to Order Management (Optional):**
   - Re-add supplies_to_order table functionality
   - Create UI for managing supply lists per project
   - Track ordered vs received status
   - Integration with inventory system

**Dependencies (Completed):** werkzeug

**Dependencies (Pending):**
- google-auth-oauthlib
- google-auth-httplib2
- flask-mail (for email verification)

**Architecture Notes:**
- All user data is scoped with user_id to maintain multi-user isolation
- Foreign keys enforce referential integrity
- Sessions persist for 30 days with optional renewal
- Dark mode preference syncs between client (localStorage) and server (database)

**Next Steps:**
1. Implement Google OAuth 2.0 login flow
2. Add email verification system
3. Re-enable supplies_to_order table with UI
4. Add password reset functionality
5. Implement email notifications for project updates

---

### 2. Progress Tracking

**Description:** Add "active patterns" status, track rows/rounds completed, calculate percentage completion, and attach photos of progress.

**Features:**
- Add "active patterns" status
- Track rows/rounds completed
- Calculate percentage completion
- Attach photos of progress
- Progress history timeline
- Pause/resume pattern tracking

**Database Schema:**
- `pattern_progress` table:
  - `id` (INTEGER PRIMARY KEY)
  - `user_id` (INTEGER NOT NULL) - Foreign key to users
  - `pattern_id` (INTEGER NOT NULL) - Foreign key to patterns
  - `rows_completed` (INTEGER) - for knitting
  - `rounds_completed` (INTEGER) - for crochet
  - `percentage_complete` (REAL)
  - `status` (TEXT) - 'not started', 'in progress', 'paused', 'completed'
  - `progress_photos` (BLOB) - store multiple photos
  - `notes` (TEXT)
  - `started_at` (TIMESTAMP)
  - `completed_at` (TIMESTAMP)
  - `updated_at` (TIMESTAMP)

**Implementation Steps:**
1. Create progress tracking tables
2. Build progress update UI
3. Add photo upload functionality
4. Calculate and display completion percentage
5. Create progress timeline view
6. Add statistics dashboard

**Dependencies:** pillow (for image handling)

---

### 3. Accessibility Improvements

**Description:** Enhance accessibility for users with different needs including vision, hearing, and cognitive disabilities.

**Features:**
- Dark mode for patterns (already have)
- High contrast options
- Text-to-speech for instructions
- Adjustable font sizes
- Dyslexia-friendly fonts
- Keyboard navigation support
- Screen reader optimization (ARIA labels)
- Reduced motion options
- Color blind-friendly color schemes

**Implementation Steps:**
1. Add high contrast CSS theme variant
2. Implement text-to-speech using Web Speech API or similar
3. Add font size adjustment controls
4. Integrate OpenDyslexic font option
5. Add ARIA labels to all interactive elements
6. Test with screen readers (NVDA, JAWS)
7. Implement keyboard-only navigation
8. Add prefers-reduced-motion media query

**Dependencies:** web-speech-api (browser native), accessible-nprogress

**Best Practices:**
- WCAG 2.1 AA compliance target
- Color contrast ratio minimum 4.5:1
- Focus indicators on all interactive elements
- Semantic HTML structure
- Alt text for all images

---

### 4. Optimization for the iPad

**Description:** Optimize the application for iPad users with touch-friendly interfaces and tablet-specific features.

**Features:**
- Touch-friendly interface with larger tap targets (minimum 44x44px)
- Swipe gestures for navigation
- Split-screen support for iPad multitasking
- Apple Pencil support for drawing annotations
- Optimized landscape and portrait layouts
- Bottom-aligned toolbars for thumb reachability
- Responsive design that adapts to tablet screen sizes
- Gesture-based interactions (pinch to zoom, long-press)

**Implementation Steps:**
1. Increase button and interactive element sizes for touch
2. Implement swipe gesture recognition (left/right navigation)
3. Add CSS media queries for landscape/portrait orientation
4. Implement Apple Pencil support for canvas drawing
5. Test on various iPad models and screen sizes
6. Optimize form inputs for touch keyboards
7. Add gesture library (e.g., Hammer.js)
8. Test split-screen multitasking functionality

**Dependencies:** hammer.js (for gesture recognition), CSS media queries

**Best Practices:**
- Minimum 44x44px touch targets
- 8px minimum spacing between interactive elements
- Support both portrait and landscape orientations
- Use system fonts for native feel
- Test on actual iPad devices

---

### 5. Cell-Based Drawing Interface

**Description:** Create a grid-based visual pattern editor for designing knitting and crochet patterns. This allows users to draw patterns visually where each cell represents a stitch.

**Features:**
- Grid-based pattern visualization where each cell represents a stitch
- Visual grid editor for creating knitting/crochet pattern diagrams
- Color-coded cells to represent different stitch types
- Ability to click/tap cells to toggle stitch type
- Zoom in/out functionality for fine control
- Undo/redo functionality
- Export grid as visual representation
- Stitch palette selector
- Save/load pattern grids

**Implementation Steps:**
1. Create HTML5 Canvas or SVG-based grid renderer
2. Implement mouse/touch event handlers for cell selection
3. Build stitch type color palette
4. Implement zoom functionality
5. Add undo/redo stack management
6. Create export functionality to image/SVG
7. Build stitch palette UI component
8. Add grid customization options (size, colors)

**Future Enhancement:** 
- Row-by-row instruction input system that reads the grid and generates instructions automatically
- Pattern templates and presets
- Drag-and-drop stitch patterns
- Real-time preview of finished pattern

**Dependencies:** fabric.js or konva.js (for canvas manipulation), or SVG.js (for SVG approach)

**Technical Considerations:**
- Performance optimization for large grids (1000+ cells)
- Touch performance on tablets
- Mobile browser compatibility
- Memory management for undo/redo stack

---

### 6. Crochet & Knitting Pattern Data Types

**Description:** Create comprehensive data models to store crochet and knitting patterns with instructions, images, and metadata.

**Crochet Pattern Schema:**
- `id` (INTEGER PRIMARY KEY)
- `user_id` (INTEGER NOT NULL) - Foreign key to users
- `name` (TEXT NOT NULL)
- `description` (TEXT)
- `skill_level` (TEXT) - Beginner, Intermediate, Advanced
- `pattern_image` (BLOB)
- `yarn_weight` (TEXT) - DK, Worsted, Bulky, etc.
- `finished_dimensions` (TEXT) - e.g., "12 x 24 inches"
- `estimated_time` (INTEGER) - hours
- `notes` (TEXT)
- `created_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP)

**Crochet Pattern Instructions:**
- `id` (INTEGER PRIMARY KEY)
- `pattern_id` (INTEGER NOT NULL) - Foreign key to crochet_patterns
- `step_number` (INTEGER)
- `instruction` (TEXT NOT NULL)
- `image` (BLOB)
- `notes` (TEXT)

**Knitting Pattern Schema:**
- `id` (INTEGER PRIMARY KEY)
- `user_id` (INTEGER NOT NULL) - Foreign key to users
- `name` (TEXT NOT NULL)
- `description` (TEXT)
- `skill_level` (TEXT) - Beginner, Intermediate, Advanced
- `pattern_image` (BLOB)
- `yarn_weight` (TEXT) - Fingering, Sport, DK, Worsted, Bulky, etc.
- `needle_size` (TEXT) - e.g., "US 6 (4.0mm)"
- `finished_dimensions` (TEXT)
- `stitch_count` (INTEGER) - Cast on stitches
- `estimated_time` (INTEGER) - hours
- `notes` (TEXT)
- `created_at` (TIMESTAMP DEFAULT CURRENT_TIMESTAMP)
- `updated_at` (TIMESTAMP)

**Knitting Pattern Instructions:**
- `id` (INTEGER PRIMARY KEY)
- `pattern_id` (INTEGER NOT NULL) - Foreign key to knitting_patterns
- `row_number` (INTEGER)
- `instruction` (TEXT NOT NULL)
- `image` (BLOB)
- `stitch_abbreviations` (TEXT) - JSON format for abbreviations used
- `notes` (TEXT)

**Common Stitches Reference Table:**
- `id` (INTEGER PRIMARY KEY)
- `craft_type` (TEXT) - 'crochet' or 'knitting'
- `abbreviation` (TEXT NOT NULL)
- `full_name` (TEXT NOT NULL)
- `description` (TEXT)

---

### 7. Pattern Import from PDF/Text

**Description:** Allow users to upload PDF or text files containing patterns, which are parsed by AI and converted into structured CrochetPattern/KnittingPattern objects.

**Implementation Steps:**

1. **PDF/Text Extraction:**
   - Use `PyPDF2` or `pdfplumber` for PDF extraction
   - Extract text content and basic structure

2. **Pattern Recognition AI:**
   - Use OpenAI GPT API or local LLM (Ollama) to analyze pattern text
   - Train/prompt model to recognize:
     - Pattern metadata (name, skill level, yarn weight, etc.)
     - Individual instructions/steps
     - Materials and tools required
     - Abbreviations used

3. **Validation & Preview:**
   - Show user parsed pattern with confidence scores
   - Allow manual corrections before saving
   - Flag ambiguous or unrecognized sections

4. **Database Storage:**
   - Save parsed pattern to appropriate table
   - Link to user account
   - Store original file for reference

**Challenges & Limitations:**
- Pattern formatting varies greatly across sources
- AI may misinterpret complex instructions
- Abbreviations differ between patterns and crafts
- Images in PDFs difficult to extract and associate
- Manual review required for accuracy

**Suggested Approach:**
- Start with well-formatted, standardized patterns
- Build abbreviation dictionary first
- Use OpenAI API with specific prompt engineering
- Implement user feedback loop for model improvement
- Consider hybrid approach: AI parsing + user verification

**Dependencies:** pdfplumber, openai, langchain

---

## Additional Suggestions

### A. Pattern Search & Filtering
- Add full-text search for patterns by name, materials, skill level
- Filter by craft type, estimated time, yarn weight
- Bookmark/favorite patterns
- Share patterns with other users (public/private)

### B. Material Linking
- Link crochet/knitting patterns to yarns in inventory
- Calculate yarn required vs. on-hand
- Alert when starting pattern with insufficient materials
- Track yarn usage across multiple projects

### C. Pattern Community Features
- User profiles with pattern galleries
- Rate and review patterns
- Comment sections
- Pattern difficulty feedback
- Tag system for patterns

### D. Stitch Dictionary
- Interactive visual stitch guide
- Video links for stitch tutorials
- Animated stitch demonstrations
- Stitch variation alternatives

### E. Mobile App
- React Native or Flutter app for on-the-go access
- Progress photos from mobile camera
- Voice notes during crafting
- Offline pattern access

### F. Integration with External Platforms
- Import patterns from Ravelry API
- Export patterns to PDF
- Sync with calendar for project deadlines
- Integration with craft supply retailers

### G. AI Pattern Generation
- Generate custom patterns based on parameters
- Suggest pattern variations
- Estimate yarn requirements from dimensions

### H. Analytics & Insights
- Time spent on each pattern/project
- Most used stitches/techniques
- Yarn usage statistics
- Project completion rates

---

## Priority Roadmap

**Phase 1 (MVP):**
- User authentication (local + Google Sign-In)
- Progress tracking basics
- Accessibility improvements (dark mode, font sizes)
- Basic pattern creation UI
- Manual pattern entry form

**Phase 2:**
- Pattern instruction step-by-step viewer
- Pattern-to-yarn linking
- Stitch dictionary
- Enhanced progress tracking with photos

**Phase 3:**
- PDF/text import with basic AI parsing
- Pattern search and filtering
- User profiles
- Community features

**Phase 4:**
- Advanced AI features
- Mobile app
- Analytics dashboard

---

## Technical Debt & Considerations

1. **Database Normalization:** Consider denormalizing some pattern data for performance
2. **File Storage:** Implement cloud storage (AWS S3) for pattern images instead of BLOB
3. **API Rate Limiting:** If using OpenAI, implement caching and rate limiting
4. **Testing:** Create comprehensive test suite for pattern parsing AI
5. **Documentation:** Document AI prompt engineering process for maintainability
6. **Security:** Validate all user uploads (PDFs, images) for malicious content
7. **Performance:** Implement pagination for large pattern lists
