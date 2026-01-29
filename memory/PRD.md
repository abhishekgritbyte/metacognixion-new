# MetaCognixion - Product Requirements Document

## Overview
MetaCognixion is a multi-page website for a founder-led execution partner targeting early-stage and growth-stage founders. The website is designed to communicate deep founder credibility, be honest and experience-driven, and convert serious founders while filtering noise.

## Completed Features (as of January 2026)
- ✅ Multi-page website with 17+ pages
- ✅ Pill/tube-style navigation with dropdown menus
- ✅ Custom line-art illustrations integrated
- ✅ Blog listing page with category filtering and search
- ✅ Individual blog post pages with full article content
- ✅ **Blog pages connected to backend API** with fallback to static content
- ✅ Related articles section on blog posts
- ✅ Scroll to top on navigation
- ✅ Mobile responsive design
- ✅ **Admin CRM Dashboard** with lead management
- ✅ **Lead capture system** with phone number field
- ✅ **Team management** with invite functionality
- ✅ **Blog management** (create, edit, publish, unpublish)
- ✅ **JWT Authentication** with password change
- ✅ MongoDB backend for data persistence
- ✅ **Case Studies page** with 4 detailed case studies (Construction, Skydiving ERP, AI Orchestration, AI Onboarding)

## Admin Dashboard Features
- **URL**: `/admin` (login at `/admin/login`)
- **Admin Login**: pramod.np@gritbyte.com / Gritbyte@2024! (credentials unchanged)
- **Dashboard**: Lead stats, pipeline visualization, recent leads, quick actions
- **Leads CRM**: View, filter, search, update status, add notes, delete leads
- **Team**: View team members, invite new members (generates temp password)
- **Blog**: Create/edit posts, publish/unpublish, delete
- **Settings**: Change password

## Tech Stack
- **Frontend**: React.js with React Router
- **Backend**: FastAPI (Python)
- **Database**: MongoDB
- **Auth**: JWT tokens (24-hour expiration)
- **Styling**: Tailwind CSS + Custom Design System + @tailwindcss/typography
- **Components**: shadcn/ui primitives
- **Animation**: Framer Motion
- **Icons**: Lucide React

## Design System

### Color Palette (HSL Format)
- **Primary**: Warm charcoal (`220 13% 18%`) - grounded, professional
- **Background**: Warm off-white (`45 29% 97%`)
- **Accent**: Subtle olive green (`85 25% 35%`) - growth, execution
- **Warm**: Orange accent (`24 75% 50%`) for prominent CTAs

### Typography
- **Headings**: EB Garamond (serif)
- **Body**: Inter (sans-serif)
- **Font Scale**: Standard Tailwind scale with custom utilities

### Key Design Principles
- Founder-to-founder tone: calm, grounded, credible
- No agency language, no buzzwords
- Generous whitespace
- Subtle animations and transitions

## Page Structure

### 1. Home Page (`/`)
- Hero section with key message: "Founders don't fail because of bad ideas. They fail because clarity comes too late."
- Golden Circle section (Why, How, What)
- Who This Is For section
- Final CTA section

### 2. Why We Exist (`/why-we-exist`)
- Founder story and lessons learned
- Founding philosophy principles

### 3. Who We Help (`/who-we-help`)
- Early-Stage Founders (Pre-seed to Seed)
- Growth-Stage Founders (Seed to Series A)
- Mindset traits that fit

### 4. Who This Is NOT For (`/not-for-everyone`)
- Clear disqualification criteria
- Transparency about fit

### 5. How We Help (`/how-we-help`)
- Core approach and methodology
- What makes MetaCognixion different

### 6. What We Do (`/what-we-do`)
- Launch & Validation (3-6 weeks)
- Product Execution & Scaling (ongoing)
- Revenue-First SaaS & Internal Tools

### 7. What We Build (`/what-we-build`)
- Revenue-First SaaS
- Lean MVPs
- AI-Enabled Internal Systems
- Building principles

### 8. Our Process (`/process`)
- 5-step process from wishlist to scale
- Process principles

### 9. Pricing (`/pricing`)
- Launch & Validation: $8,000 - $15,000
- Product Execution: $12,000 - $25,000/mo
- Custom Build: $20,000 - $75,000+
- FAQ section

### 10. Engagement Types (`/engagements`)
- Launch & Validation details
- Scale & Product Support details
- How to choose

### 11. Terms & Conditions (`/terms`)
- Simple, clear terms
- No legal jargon

### 12. Blog (`/blog`)
- Category filters: Validation, Product, Founder Mindset, Scaling
- Search functionality
- 15 blog articles with full content
- Individual blog post pages (`/blog/:id`)
- Related articles section at bottom of posts
- Author byline and share buttons
- Prose typography for rich article formatting

### 13. About the Company (`/about`)
- Company values
- Evolution story
- Why a lean team

### 14. Founder Story (`/founder`)
- First-person narrative
- Honest, credible story

### 15. Contact / Submit Wishlist (`/contact`)
- Comprehensive intake form
- Lead qualification fields
- Expectations sidebar
- Success state on submission

### 16. Dashboard (`/dashboard`)
- Stats cards: Serious Founders, Conversion Rate, Pipeline, Response Time
- Tabs: Recent Leads, Insights, Funnel
- Mock data for demonstration

## Components

### Layout Components
- `Layout.jsx` - Main wrapper with Navbar and Footer
- `Navbar.jsx` - Sticky navigation with dropdown menus
- `Footer.jsx` - Site-wide footer with links

### UI Components (shadcn/ui)
- Button (with custom variants: accent, warm, subtle)
- Card
- Badge
- Accordion
- Tabs
- Table
- Progress
- Input, Textarea, Label
- Select, RadioGroup
- Sheet (mobile menu)
- Dropdown Menu

## Primary CTAs
- **Primary**: "Submit Your Wishlist" → `/contact`
- **Secondary**: "See How We Work" → `/process`
- **Secondary**: "Is This Right for Me?" → `/who-we-help`

## SEO & AI Discovery
- Clear H1/H2/H3 hierarchy
- Direct, plain language
- FAQ blocks for featured snippets
- Internal linking structure
- Semantic HTML structure

## Illustration Guidelines

### Style Rules
- **Type**: Minimal line-sketch illustrations (not photos)
- **Style**: Single-stroke or thin-stroke outlines
- **No fills or heavy shading**
- **Human, imperfect lines**
- **Abstract people, desks, paths, conversations**
- **Calm, thoughtful posture**
- **No exaggerated expressions**

### Allowed Themes
- Founder thinking alone
- Small team collaborating
- Path from idea → clarity
- Reducing chaos into structure
- Calm decision-making

### Avoid
- Rocket ships
- Explosions
- Growth charts going up aggressively
- Stock-style characters

### Current Illustrations Used
- **Hero (Homepage)**: Chaos vs Clarity Scale - Balance showing transformation from chaos to structure
  - URL: `https://customer-assets.emergentagent.com/job_clarity-partner-1/artifacts/f1qj89j6_Gemini_Generated_Image_5oa1jd5oa1jd5oa1.png`
- **Who This Is For (Homepage)**: Person writing with question marks - Founder thinking and questioning
  - URL: `https://customer-assets.emergentagent.com/job_clarity-partner-1/artifacts/struesq8_Gemini_Generated_Image_ovqcqiovqcqiovqc.png`
- **Why We Exist**: Person reading/thinking with book
  - URL: `https://customer-assets.emergentagent.com/job_clarity-partner-1/artifacts/i6qwclhr_Gemini_Generated_Image_fzv9vufzv9vufzv9.png`
- **Process**: Hand holding book with abstract sketches - Ideas to structure
  - URL: `https://customer-assets.emergentagent.com/job_clarity-partner-1/artifacts/wuoxe746_Gemini_Generated_Image_qr734qr734qr734q.png`
- **Founder Story**: Hand pointing at book with organic shapes - From ideas to execution
  - URL: `https://customer-assets.emergentagent.com/job_clarity-partner-1/artifacts/zesmd1gi_Gemini_Generated_Image_ogr4xmogr4xmogr4.png`
- **About**: Chaos vs Clarity Scale (reused from hero)

## Mock Data / Prototype Notes
- Public blog pages now connected to `/api/blogs/public` API
- Blog pages have fallback to static content when API returns no posts (for demo purposes)
- Admin blog management creates real posts in MongoDB database
- Lead capture is fully functional via contact form and backend API

## API Endpoints
### Authentication
- `POST /api/auth/login` - Login with email/password
- `GET /api/auth/me` - Get current user
- `PUT /api/auth/me/password` - Change password
- `POST /api/auth/invite` - Invite new team member (admin only)
- `GET /api/auth/users` - List all users (admin only)
- `PUT /api/auth/users/:id` - Update user (admin only)
- `DELETE /api/auth/users/:id` - Deactivate user (admin only)
- `POST /api/auth/users/:id/reset-password` - Reset user password (admin only)

### Leads
- `POST /api/leads` - Create lead (public - contact form)
- `GET /api/leads` - List leads (auth required)
- `GET /api/leads/stats` - Get lead statistics (auth required)
- `GET /api/leads/:id` - Get lead by ID (auth required)
- `PUT /api/leads/:id` - Update lead (auth required)
- `DELETE /api/leads/:id` - Delete lead (auth required)

### Blogs
- `GET /api/blogs/public` - List published blogs (public)
- `GET /api/blogs/public/:id` - Get published blog (public)
- `POST /api/blogs` - Create blog (auth required)
- `GET /api/blogs` - List all blogs (auth required)
- `GET /api/blogs/:id` - Get blog (auth required)
- `PUT /api/blogs/:id` - Update blog (auth required)
- `DELETE /api/blogs/:id` - Delete blog (auth required)
- `POST /api/blogs/:id/publish` - Publish blog (auth required)
- `POST /api/blogs/:id/unpublish` - Unpublish blog (auth required)

## Future Considerations / Backlog
- **P1**: Retell AI integration for lead qualification calls
- **P2**: Full Team Management Implementation (email invites, password reset emails)
- **P2**: AI-Powered Orchestration System (payroll, project management, invoicing)
- **P3**: SEO optimization (meta tags, sitemap, robots.txt)
- **P3**: Email notifications for form submissions
