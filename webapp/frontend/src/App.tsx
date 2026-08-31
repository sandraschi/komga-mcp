import {
	BookOpen,
	Brain,
	ChevronLeft,
	ChevronRight,
	Grid3X3,
	HelpCircle,
	Inbox,
	LayoutDashboard,
	Library,
	List,
	MessageSquare,
	ScrollText,
	Search,
	Settings,
	SlidersHorizontal,
	Wrench,
} from "lucide-react";
import { useMemo, useState } from "react";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";

const pages = [
	{ path: "/", label: "Dashboard", icon: LayoutDashboard },
	{ path: "/libraries", label: "Libraries", icon: Library },
	{ path: "/series", label: "Series", icon: BookOpen },
	{ path: "/books", label: "Books", icon: Inbox },
	{ path: "/inbox", label: "Inbox", icon: Inbox },
	{ path: "/tools", label: "Tools", icon: Wrench },
	{ path: "/skills", label: "Skills", icon: Brain },
	{ path: "/chat", label: "Chat", icon: MessageSquare },
	{ path: "/settings", label: "Settings", icon: Settings },
	{ path: "/help", label: "Help", icon: HelpCircle },
	{ path: "/logs", label: "Logs", icon: ScrollText },
];

// mock data generators - 18 items for pagination demo
const MOCK_LIBS = Array.from({ length: 18 }, (_, i) => ({
	id: `lib-${i + 1}`,
	name:
		[
			"Joe Mocky Manga",
			"Sandra Mockinger Comics",
			"Goliath BD",
			"Shonen Jump Mock",
			"Seinen Vault",
			"Euro Comics Mock",
		][i % 6] + ` #${i + 1}`,
	type: ["MANGA", "COMIC", "BD"][i % 3],
	books: 12 + i * 3,
	series: 4 + i,
	updated: `2026-08-${String(10 + (i % 20)).padStart(2, "0")}`,
}));
const MOCK_SERIES = Array.from({ length: 24 }, (_, i) => ({
	id: `ser-${i + 1}`,
	name:
		[
			"Mock One Piece",
			"Sandra Mockinger Tales",
			"Berserk Mock",
			"Akira Mock",
			"Tintin Mock",
			"Asterix Mock",
		][i % 6] + ` ${i + 1}`,
	library: MOCK_LIBS[i % MOCK_LIBS.length].name,
	books: 3 + (i % 8),
	progress: Math.round(Math.random() * 100),
	status: ["ONGOING", "COMPLETED"][i % 2],
}));
const MOCK_BOOKS = Array.from({ length: 32 }, (_, i) => ({
	id: `book-${i + 1}`,
	title: `Chapter ${i + 1}: ${["Awakening", "Descent", "Revelation", "Echo", "Storm", "Legacy"][i % 6]}`,
	series: MOCK_SERIES[i % MOCK_SERIES.length].name,
	pages: 24 + (i % 40),
	progress:
		i % 3 === 0 ? 100 : i % 3 === 1 ? Math.round(Math.random() * 90) : 0,
}));

function usePaged<T>(items: T[], pageSize = 12) {
	const [page, setPage] = useState(1);
	const [q, setQ] = useState("");
	const [sort, setSort] = useState("name");
	const [view, setView] = useState<"grid" | "list">("grid");
	const filtered = useMemo(() => {
		let f = items.filter((x) =>
			JSON.stringify(x).toLowerCase().includes(q.toLowerCase()),
		);
		f = [...f].sort((a: any, b: any) => {
			if (sort === "name")
				return (a.name || a.title || "").localeCompare(b.name || b.title || "");
			if (sort === "newest")
				return (b.updated || b.id).localeCompare(a.updated || a.id);
			if (sort === "books") return (b.books || 0) - (a.books || 0);
			return 0;
		});
		return f;
	}, [items, q, sort]);
	const total = filtered.length;
	const totalPages = Math.max(1, Math.ceil(total / pageSize));
	const cur = Math.min(page, totalPages);
	const slice = filtered.slice((cur - 1) * pageSize, cur * pageSize);
	return {
		q,
		setQ,
		sort,
		setSort,
		view,
		setView,
		page: cur,
		setPage,
		total,
		totalPages,
		slice,
		hasMore: cur < totalPages,
		hasPrev: cur > 1,
	};
}

function Toolbar({
	q,
	setQ,
	sort,
	setSort,
	view,
	setView,
	total,
}: {
	q: string;
	setQ: any;
	sort: string;
	setSort: any;
	view: string;
	setView: any;
	total: number;
}) {
	return (
		<div className="flex flex-wrap gap-3 items-center mb-4">
			<div className="relative flex-1 min-w-[220px]">
				<Search size={16} className="absolute left-3 top-2.5 text-slate-500" />
				<input
					data-testid="filter-input"
					value={q}
					onChange={(e) => setQ(e.target.value)}
					placeholder="Filter by name, type..."
					className="w-full pl-9 pr-3 py-2 bg-slate-800 border border-slate-700 rounded-lg text-sm"
				/>
			</div>
			<div className="flex items-center gap-2">
				<SlidersHorizontal size={14} className="text-slate-400" />
				<select
					data-testid="sort-select"
					value={sort}
					onChange={(e) => setSort(e.target.value)}
					className="bg-slate-800 border border-slate-700 rounded-lg px-3 py-2 text-sm"
				>
					<option value="name">Sort: Name A-Z</option>
					<option value="books">Sort: Books</option>
					<option value="newest">Sort: Newest</option>
				</select>
			</div>
			<div className="flex border border-slate-700 rounded-lg overflow-hidden">
				<button
					data-testid="view-grid"
					onClick={() => setView("grid")}
					className={`px-3 py-2 ${view === "grid" ? "bg-cyan-600" : "bg-slate-800"}`}
				>
					<Grid3X3 size={14} />
				</button>
				<button
					data-testid="view-list"
					onClick={() => setView("list")}
					className={`px-3 py-2 ${view === "list" ? "bg-cyan-600" : "bg-slate-800"}`}
				>
					<List size={14} />
				</button>
			</div>
			<span data-testid="total-count" className="text-xs text-slate-400">
				{total} items
			</span>
		</div>
	);
}
function Pagination({
	page,
	setPage,
	totalPages,
}: { page: number; setPage: any; totalPages: number }) {
	return (
		<div className="flex items-center justify-between mt-4">
			<button
				data-testid="prev-page"
				disabled={page <= 1}
				onClick={() => setPage((p: number) => Math.max(1, p - 1))}
				className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded disabled:opacity-30 flex gap-1 items-center"
			>
				<ChevronLeft size={14} /> Prev
			</button>
			<span data-testid="page-indicator" className="text-sm text-slate-400">
				Page {page} / {totalPages}
			</span>
			<button
				data-testid="next-page"
				disabled={page >= totalPages}
				onClick={() => setPage((p: number) => p + 1)}
				className="px-3 py-1.5 bg-slate-800 border border-slate-700 rounded disabled:opacity-30 flex gap-1 items-center"
			>
				Next <ChevronRight size={14} />
			</button>
		</div>
	);
}

function LibrariesPage() {
	const p = usePaged(MOCK_LIBS, 12);
	return (
		<div className="p-6">
			<h2
				className="text-xl font-bold mb-4 flex gap-2 items-center"
				data-testid="page-title"
			>
				Libraries{" "}
				<span className="bg-yellow-500 text-black text-xs px-2 py-0.5 rounded">
					MOCK
				</span>
			</h2>
			<Toolbar
				q={p.q}
				setQ={p.setQ}
				sort={p.sort}
				setSort={p.setSort}
				view={p.view}
				setView={p.setView}
				total={p.total}
			/>
			{p.view === "grid" ? (
				<div
					data-testid="libraries-grid"
					className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
				>
					{p.slice.map((x) => (
						<div
							key={x.id}
							data-testid="library-card"
							className="bg-slate-900 border border-slate-800 rounded-xl p-4 hover:border-cyan-700 transition"
						>
							<div className="font-semibold text-sm">{x.name}</div>
							<div className="text-xs text-slate-400 mt-1">
								{x.type} · {x.series} series · {x.books} books
							</div>
							<div className="text-xs text-slate-500 mt-2">
								Updated {x.updated}
							</div>
							<div className="mt-3 text-xs">
								<span className="bg-cyan-900 text-cyan-300 px-2 py-0.5 rounded">
									{x.type}
								</span>
							</div>
						</div>
					))}
				</div>
			) : (
				<div
					data-testid="libraries-list"
					className="border border-slate-800 rounded-xl overflow-hidden"
				>
					<table className="w-full text-sm">
						<thead className="bg-slate-900 text-slate-400">
							<tr>
								<th className="text-left p-3">Name</th>
								<th className="text-left p-3">Type</th>
								<th className="text-right p-3">Series</th>
								<th className="text-right p-3">Books</th>
							</tr>
						</thead>
						<tbody>
							{p.slice.map((x) => (
								<tr
									key={x.id}
									data-testid="library-row"
									className="border-t border-slate-800 hover:bg-slate-900"
								>
									<td className="p-3">{x.name}</td>
									<td className="p-3">{x.type}</td>
									<td className="p-3 text-right">{x.series}</td>
									<td className="p-3 text-right">{x.books}</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
			<Pagination page={p.page} setPage={p.setPage} totalPages={p.totalPages} />
		</div>
	);
}
function SeriesPage() {
	const p = usePaged(MOCK_SERIES, 12);
	return (
		<div className="p-6">
			<h2
				className="text-xl font-bold mb-4 flex gap-2 items-center"
				data-testid="page-title"
			>
				Series{" "}
				<span className="bg-yellow-500 text-black text-xs px-2 py-0.5 rounded">
					MOCK
				</span>
			</h2>
			<Toolbar
				q={p.q}
				setQ={p.setQ}
				sort={p.sort}
				setSort={p.setSort}
				view={p.view}
				setView={p.setView}
				total={p.total}
			/>
			{p.view === "grid" ? (
				<div
					data-testid="series-grid"
					className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
				>
					{p.slice.map((x) => (
						<div
							key={x.id}
							data-testid="series-card"
							className="bg-slate-900 border border-slate-800 rounded-xl p-4"
						>
							<div className="font-semibold text-sm">{x.name}</div>
							<div className="text-xs text-slate-400 mt-1">
								{x.library} · {x.books} books · {x.status}
							</div>
							<div className="mt-2 h-1.5 bg-slate-800 rounded-full overflow-hidden">
								<div
									className="h-full bg-cyan-600"
									style={{ width: `${x.progress}%` }}
									data-testid="progress-bar"
								/>
							</div>
							<div className="text-xs text-slate-500 mt-1">
								{x.progress}% read
							</div>
						</div>
					))}
				</div>
			) : (
				<div
					data-testid="series-list"
					className="border border-slate-800 rounded-xl overflow-hidden"
				>
					<table className="w-full text-sm">
						<thead className="bg-slate-900 text-slate-400">
							<tr>
								<th className="text-left p-3">Series</th>
								<th className="text-left p-3">Library</th>
								<th className="text-right p-3">Books</th>
								<th className="text-right p-3">Progress</th>
							</tr>
						</thead>
						<tbody>
							{p.slice.map((x) => (
								<tr
									key={x.id}
									data-testid="series-row"
									className="border-t border-slate-800"
								>
									<td className="p-3">{x.name}</td>
									<td className="p-3">{x.library}</td>
									<td className="p-3 text-right">{x.books}</td>
									<td className="p-3 text-right">{x.progress}%</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
			<Pagination page={p.page} setPage={p.setPage} totalPages={p.totalPages} />
		</div>
	);
}
function BooksPage() {
	const p = usePaged(MOCK_BOOKS, 16);
	return (
		<div className="p-6">
			<h2
				className="text-xl font-bold mb-4 flex gap-2 items-center"
				data-testid="page-title"
			>
				Books{" "}
				<span className="bg-yellow-500 text-black text-xs px-2 py-0.5 rounded">
					MOCK
				</span>
			</h2>
			<Toolbar
				q={p.q}
				setQ={p.setQ}
				sort={p.sort}
				setSort={p.setSort}
				view={p.view}
				setView={p.setView}
				total={p.total}
			/>
			{p.view === "grid" ? (
				<div
					data-testid="books-grid"
					className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3"
				>
					{p.slice.map((x) => (
						<div
							key={x.id}
							data-testid="book-card"
							className="bg-slate-900 border border-slate-800 rounded-lg p-3 text-center"
						>
							<div className="aspect-[3/4] bg-gradient-to-br from-slate-800 to-slate-700 rounded flex items-center justify-center text-2xl">
								📚
							</div>
							<div className="font-medium text-xs mt-2 truncate">{x.title}</div>
							<div className="text-[11px] text-slate-400 truncate">
								{x.series}
							</div>
							<div className="text-[11px] mt-1">
								{x.pages} pages ·{" "}
								{x.progress === 100
									? "Read"
									: x.progress === 0
										? "Unread"
										: `${x.progress}%`}
							</div>
							<div className="mt-1.5 h-1 bg-slate-800 rounded-full overflow-hidden">
								<div
									className={`h-full ${x.progress === 100 ? "bg-green-600" : x.progress === 0 ? "bg-slate-600" : "bg-cyan-600"}`}
									style={{ width: `${x.progress}%` }}
								/>
							</div>
						</div>
					))}
				</div>
			) : (
				<div
					data-testid="books-list"
					className="border border-slate-800 rounded-xl overflow-hidden"
				>
					<table className="w-full text-sm">
						<thead className="bg-slate-900 text-slate-400">
							<tr>
								<th className="text-left p-3">Title</th>
								<th className="text-left p-3">Series</th>
								<th className="text-right p-3">Pages</th>
								<th className="text-right p-3">Progress</th>
							</tr>
						</thead>
						<tbody>
							{p.slice.map((x) => (
								<tr
									key={x.id}
									data-testid="book-row"
									className="border-t border-slate-800"
								>
									<td className="p-3">{x.title}</td>
									<td className="p-3">{x.series}</td>
									<td className="p-3 text-right">{x.pages}</td>
									<td className="p-3 text-right">{x.progress}%</td>
								</tr>
							))}
						</tbody>
					</table>
				</div>
			)}
			<Pagination page={p.page} setPage={p.setPage} totalPages={p.totalPages} />
		</div>
	);
}

function ToolsPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Tools
			</h2>
			<div className="mt-4 grid gap-3">
				<div
					data-testid="tool-card"
					className="bg-slate-900 border border-slate-800 rounded p-4"
				>
					<div className="font-mono text-sm">komga_library (list, get)</div>
					<div className="text-xs text-slate-400">
						Libraries with limit/offset pagination
					</div>
				</div>
				<div
					data-testid="tool-card"
					className="bg-slate-900 border border-slate-800 rounded p-4"
				>
					<div className="font-mono text-sm">
						komga_series (list, search, get)
					</div>
				</div>
				<div
					data-testid="tool-card"
					className="bg-slate-900 border border-slate-800 rounded p-4"
				>
					<div className="font-mono text-sm">
						komga_books (list, get, mark_progress)
					</div>
				</div>
				<div
					data-testid="tool-card"
					className="bg-slate-900 border border-slate-800 rounded p-4"
				>
					<div className="font-mono text-sm">
						show_komga_status_prefab (app=True)
					</div>
				</div>
			</div>
		</div>
	);
}
function SkillsPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Skills
			</h2>
			<div className="mt-3 bg-slate-900 border border-slate-800 rounded p-4 text-sm">
				Skill: komga-expert — use libraries → series → books flow. SKILL.md at{" "}
				<code>skills/komga-expert/SKILL.md</code>
			</div>
		</div>
	);
}
function ChatPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Chat
			</h2>
			<div
				className="mt-3 border border-slate-800 rounded p-4 text-sm text-slate-400"
				data-testid="chat-empty"
			>
				Skill-first chat — ask "list my manga libraries" or "search series
				Mock". History in localStorage.
			</div>
		</div>
	);
}
function SettingsPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Settings
			</h2>
			<div
				className="mt-3 bg-slate-900 border border-slate-800 rounded p-4"
				data-testid="provider-probe"
			>
				<div className="text-sm">LLM Provider Probe</div>
				<div className="text-xs text-slate-400 mt-1">
					Ollama http://localhost:11434 · LM Studio http://localhost:1234
				</div>
				<div
					className="mt-2 w-3 h-3 bg-yellow-500 rounded-full"
					data-testid="provider-dot"
				/>
			</div>
			<div className="mt-3 text-xs text-slate-500">
				Backend :11187 Frontend :11188 Health GET /api/health
			</div>
		</div>
	);
}
function HelpPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Help
			</h2>
			<div className="mt-3 prose prose-invert text-sm">
				<p>
					Architecture: FastMCP 3.4 + Starlette on 11187, Vite on 11188. CORS
					explicit localhost.
				</p>
				<p>Ports: see WEBAPP_PORTS.md. Onboarding: docs/ONBOARDING.md.</p>
			</div>
		</div>
	);
}
function LogsPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Logs
			</h2>
			<div
				className="mt-3 bg-black border border-slate-800 rounded p-3 font-mono text-xs"
				data-testid="logs-view"
			>
				No logs yet (mock). Real logs from GET /api/logs when configured.
			</div>
		</div>
	);
}
function InboxPage() {
	return (
		<div className="p-6">
			<h2 className="text-xl font-bold" data-testid="page-title">
				Inbox
			</h2>
			<div className="mt-3 text-sm text-slate-400" data-testid="inbox-empty">
				No notifications (mock). Komga webhooks will appear here.
			</div>
		</div>
	);
}
function Dashboard() {
	return (
		<div className="p-6">
			<div className="bg-slate-900 rounded-xl p-6 border border-slate-800">
				<h1 className="text-2xl font-bold">
					komga-mcp - Comics & Manga Dashboard
				</h1>
				<p className="text-slate-400">
					MOCK mode — configure KOMGA_URL in .env to go live · Komga 1.26.3
					NextUI beta
				</p>
				<a
					data-testid="onboarding-cue"
					href="/onboarding"
					className="mt-4 inline-block bg-red-600 text-white px-6 py-3 rounded-lg font-bold"
				>
					Onboard — Connect Komga
				</a>
				<div className="grid grid-cols-3 gap-4 mt-6">
					<div className="bg-slate-800 p-4 rounded" data-testid="kpi-libraries">
						<div className="text-sm text-slate-400">
							Libraries{" "}
							<span className="bg-yellow-500 text-black text-xs px-2 rounded">
								MOCK
							</span>
						</div>
						<div className="text-2xl">18</div>
						<div className="text-xs">Joe Mocky / Sandra Mockinger</div>
					</div>
					<div className="bg-slate-800 p-4 rounded" data-testid="kpi-series">
						<div>
							Series{" "}
							<span className="bg-yellow-500 text-black text-xs px-2 rounded">
								MOCK
							</span>
						</div>
						<div className="text-2xl">24</div>
					</div>
					<div className="bg-slate-800 p-4 rounded" data-testid="kpi-books">
						<div>Books</div>
						<div className="text-2xl">32</div>
					</div>
				</div>
				<div className="mt-6 flex gap-2 text-xs">
					<Link
						to="/libraries"
						className="bg-slate-800 border border-slate-700 px-3 py-1.5 rounded"
						data-testid="cta-libraries"
					>
						Browse Libraries
					</Link>
					<Link
						to="/series"
						className="bg-slate-800 border border-slate-700 px-3 py-1.5 rounded"
						data-testid="cta-series"
					>
						Browse Series
					</Link>
					<Link
						to="/books"
						className="bg-slate-800 border border-slate-700 px-3 py-1.5 rounded"
						data-testid="cta-books"
					>
						Browse Books
					</Link>
				</div>
			</div>
		</div>
	);
}

export default function App() {
	return (
		<BrowserRouter>
			<div className="flex min-h-screen bg-slate-950">
				<aside className="w-64 border-r border-slate-800 p-4">
					<div className="font-bold text-cyan-400">komga-mcp</div>
					<nav className="mt-4 space-y-1">
						{pages.map((p) => (
							<Link
								key={p.path}
								to={p.path}
								data-testid={`nav-${p.label.toLowerCase()}`}
								className="flex gap-2 p-2 hover:bg-slate-800 rounded"
							>
								<p.icon size={16} />
								{p.label}
							</Link>
						))}
					</nav>
					<div className="mt-6 text-xs text-slate-500">
						Backend :11187 Frontend :11188
					</div>
				</aside>
				<main className="flex-1">
					<header className="h-12 border-b border-slate-800 flex items-center px-4 justify-between">
						<div>komga-mcp</div>
						<div
							className="w-3 h-3 bg-green-500 rounded-full"
							data-testid="health-dot"
						/>
					</header>
					<Routes>
						<Route path="/" element={<Dashboard />} />
						<Route path="/libraries" element={<LibrariesPage />} />
						<Route path="/series" element={<SeriesPage />} />
						<Route path="/books" element={<BooksPage />} />
						<Route path="/inbox" element={<InboxPage />} />
						<Route path="/tools" element={<ToolsPage />} />
						<Route path="/skills" element={<SkillsPage />} />
						<Route path="/chat" element={<ChatPage />} />
						<Route path="/settings" element={<SettingsPage />} />
						<Route path="/help" element={<HelpPage />} />
						<Route path="/logs" element={<LogsPage />} />
						<Route
							path="/onboarding"
							element={
								<div className="p-6">
									<h2 className="text-xl font-bold" data-testid="page-title">
										Onboarding
									</h2>
									<p className="text-sm text-slate-400 mt-2">
										See docs/ONBOARDING.md
									</p>
								</div>
							}
						/>
						<Route path="*" element={<Dashboard />} />
					</Routes>
				</main>
			</div>
		</BrowserRouter>
	);
}
