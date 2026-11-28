import "@/App.css";
import { lazy, Suspense, useEffect, useState } from "react";
import { BrowserRouter, Routes, Route, Navigate, useParams, useLocation, useNavigationType } from "react-router-dom";
import { TOASTER_EVENT } from "./lib/notify";
import { SiteProvider } from "./lib/site";
import { AuthProvider, RequireAuth } from "./lib/auth";
import PublicLayout from "./components/public/PublicLayout";
import PageView from "./pages/public/PageView";
import FieldNotesIndex from "./pages/public/FieldNotesIndex";
import FieldNoteView from "./pages/public/FieldNoteView";
import NotFound from "./pages/public/NotFound";
// Admin pages are loaded only when an admin page is opened (visitors never download them).
const Login = lazy(() => import("./pages/admin/Login"));
const TokenPassword = lazy(() => import("./pages/admin/TokenPassword"));
const AdminLayout = lazy(() => import("./pages/admin/AdminLayout"));
const Dashboard = lazy(() => import("./pages/admin/Dashboard"));
const PagesList = lazy(() => import("./pages/admin/PagesList"));
const PageEditor = lazy(() => import("./pages/admin/PageEditor"));
const NotesList = lazy(() => import("./pages/admin/NotesList"));
const NoteEditor = lazy(() => import("./pages/admin/NoteEditor"));
const MediaLibrary = lazy(() => import("./pages/admin/MediaLibrary"));
const Menus = lazy(() => import("./pages/admin/Menus"));
const Appearance = lazy(() => import("./pages/admin/Appearance"));
const Enquiries = lazy(() => import("./pages/admin/Enquiries"));
const Seo = lazy(() => import("./pages/admin/Seo"));
const Users = lazy(() => import("./pages/admin/Users"));
const Settings = lazy(() => import("./pages/admin/Settings"));
const ImportExport = lazy(() => import("./pages/admin/ImportExport"));
const EnquirySettings = lazy(() => import("./pages/admin/EnquirySettings"));
const Traffic = lazy(() => import("./pages/admin/Traffic"));
const PagePreview = lazy(() => import("./pages/admin/Previews").then((m) => ({ default: m.PagePreview })));
const NotePreview = lazy(() => import("./pages/admin/Previews").then((m) => ({ default: m.NotePreview })));
const AdminLoading = () => <div className="admin p-10" data-testid="admin-loading">Loading…</div>;

const CHILDREN = ["rakhigarhi", "theatre", "craft-livelihood", "workshops-learning"];

function WorkChild() {
  const { child } = useParams();
  return CHILDREN.includes(child) ? <PageView pageKey={child} key={child} /> : <NotFound />;
}

function ScrollToTop() {
  const { pathname, hash } = useLocation();
  const nav = useNavigationType();
  useEffect(() => {
    if (nav !== "POP" && !hash) window.scrollTo({ top: 0, left: 0, behavior: "instant" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pathname]);
  return null;
}

function App() {
  return (
    <AuthProvider>
      <SiteProvider>
        <BrowserRouter>
          <ScrollToTop />
          <Suspense fallback={<AdminLoading />}>
          <Routes>
            <Route element={<PublicLayout />}>
              <Route path="/" element={<PageView pageKey="home" key="home" />} />
              <Route path="/about" element={<PageView pageKey="about" key="about" />} />
              <Route path="/our-work" element={<Navigate to="/" replace />} />
              <Route path="/our-work/:child" element={<WorkChild />} />
              <Route path="/field-notes" element={<FieldNotesIndex />} />
              <Route path="/field-notes/:slug" element={<FieldNoteView />} />
              <Route path="/connect" element={<PageView pageKey="connect" key="connect" />} />
              <Route path="*" element={<NotFound />} />
            </Route>
            <Route path="/admin/login" element={<Login />} />
            <Route path="/admin/reset-password" element={<TokenPassword kind="reset" />} />
            <Route path="/admin/accept-invite" element={<TokenPassword kind="invite" />} />
            <Route element={<RequireAuth><PublicLayout preview /></RequireAuth>}>
              <Route path="/admin/preview/page/:key" element={<PagePreview />} />
              <Route path="/admin/preview/note/:id" element={<NotePreview />} />
            </Route>
            <Route path="/admin" element={<RequireAuth><AdminLayout /></RequireAuth>}>
              <Route index element={<Dashboard />} />
              <Route path="pages" element={<PagesList />} />
              <Route path="pages/:key" element={<PageEditor />} />
              <Route path="field-notes" element={<NotesList />} />
              <Route path="field-notes/:id" element={<NoteEditor />} />
              <Route path="media" element={<MediaLibrary />} />
              <Route path="menus" element={<Menus />} />
              <Route path="appearance" element={<Appearance />} />
              <Route path="enquiries" element={<Enquiries />} />
              <Route path="enquiries/settings" element={<EnquirySettings />} />
              <Route path="traffic" element={<Traffic />} />
              <Route path="seo" element={<Seo />} />
              <Route path="users" element={<Users />} />
              <Route path="settings" element={<Settings />} />
              <Route path="transfer" element={<ImportExport />} />
            </Route>
          </Routes>
          </Suspense>
          <ToasterGate />
        </BrowserRouter>
      </SiteProvider>
    </AuthProvider>
  );
}


// Messages in the corner of the screen: only for the admin and for someone signed in on the website (the live editor);
// visitors never see one, so they do not download it.
const Toaster = lazy(() => import("./components/ui/sonner").then((m) => ({ default: m.Toaster })));
function ToasterGate() {
  const { pathname } = useLocation();
  const [asked, setAsked] = useState(false);
  useEffect(() => {
    const ask = () => setAsked(true);
    window.addEventListener(TOASTER_EVENT, ask);
    return () => window.removeEventListener(TOASTER_EVENT, ask);
  }, []);
  const signedIn = /(^|; )csrf_token=/.test(document.cookie);
  if (!asked && !signedIn && !pathname.startsWith("/admin")) return null;
  return <Suspense fallback={null}><Toaster position="bottom-right" /></Suspense>;
}
export default App;
