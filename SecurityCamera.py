import webview
import time
import threading

# --- الجزء الأول: الإعدادات، الأنماط، وشاشة الدخول (مطابقة للصورة) ---
html_content = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Kamerati - Absher Style</title>

    <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
    <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
    <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>

    <script src="https://cdn.tailwindcss.com"></script>

    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@300;400;600;700&display=swap" rel="stylesheet">

    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        'absher-dark': '#115e47',  // أخضر غامق جداً للخلفية
                        'absher-green': '#00975e', // أخضر أبشر الرئيسي
                        'absher-light': '#e6f6f0', // خلفية فاتحة
                        'nafath': '#2d9a60',       // أخضر نفاذ
                    },
                    fontFamily: {
                        sans: ['Cairo', 'sans-serif'],
                    }
                }
            }
        }
    </script>

    <style>
        body { font-family: 'Cairo', sans-serif; background-color: #f3f4f6; overflow-x: hidden; }

        /* تأثير الزجاج الشفاف لشاشة الدخول */
        .glass-card {
            background: rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        /* إخفاء شريط التمرير */
        ::-webkit-scrollbar { width: 0px; background: transparent; }

        /* شريط الحالة للاتصال ببايثون */
        #status-bar {
            display: none;
            position: fixed;
            bottom: 20px;
            left: 50%;
            transform: translateX(-50%);
            background: #1f2937;
            color: white;
            padding: 10px 24px;
            border-radius: 99px;
            font-size: 0.9rem;
            z-index: 9999;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            animation: slideUp 0.3s ease-out;
        }
        @keyframes slideUp { from { transform: translate(-50%, 20px); opacity: 0; } to { transform: translate(-50%, 0); opacity: 1; } }
    </style>
</head>
<body>
    <div id="root"></div>
    <div id="status-bar">جاري التحميل...</div>

    <script type="text/babel">
        const { useState, useEffect } = React;
        const IconTrash = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
                <polyline points="3 6 5 6 21 6"></polyline>
                <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
            </svg>
        );
        // --- 1. SVG Icons (Custom components to match the video style) ---
        // --- 1.1 New Icons for Settings ---
        const IconUserCircle = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
        );
        const IconLogOut = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>
        );
        const IconLock = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
        );
        const IconCloud = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M18 10h-1.26A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"></path></svg>
        );
        const IconChevronLeft = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><polyline points="15 18 9 12 15 6"></polyline></svg>
        );
        const IconShield = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="currentColor" className={className}>
                <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            </svg>
        );
        const IconCamera = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className={className}>
                <path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z" />
                <circle cx="12" cy="13" r="4" />
            </svg>
        );
        const IconHome = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"></path><polyline points="9 22 9 12 15 12 15 22"></polyline></svg>
        );
        const IconUsers = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>
        );
        const IconSettings = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>
        );
        const IconBell = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path><path d="M13.73 21a2 2 0 0 1-3.46 0"></path></svg>
        );
        const IconEye = ({ className }) => (
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className={className}><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
        );
        const IconPlus = ({ className }) => (
             <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" className={className}><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
        );

        // --- 2. Main App Component ---
        const App = () => {
            const [screen, setScreen] = useState('login'); // login, home, live, add, delegates
            const [loading, setLoading] = useState(false);

            // State for Data
            const [cameras, setCameras] = useState([
                { id: 1, name: 'كاميرا المدخل', status: 'نشطة', type: 'خارجية', isLive: true },
                { id: 2, name: 'كاميرا الحديقة', status: 'نشطة', type: 'خارجية', isLive: false },
                { id: 3, name: 'كاميرا الصالة', status: 'نشطة', type: 'داخلية', isLive: true }
            ]);

            // Function to call Python
            const callPython = (action, payload = '') => {
                if (window.pywebview) {
                    window.pywebview.api.handle_action(action, payload);
                }
            };

            const handleLogin = () => {
                setLoading(true);
                callPython('login_attempt');
                // Simulate loading delay for effect
                setTimeout(() => {
                    setLoading(false);
                    setScreen('home');
                }, 2000);
            };

            // --- Screen 1: Login (Exact Match to Image) ---
            const LoginScreen = () => (
                <div className="min-h-screen bg-gradient-to-b from-[#115e47] to-[#0b3d2e] flex flex-col items-center justify-between py-12 px-6 text-white relative overflow-hidden">

                    {/* Top Logo Area */}
                    <div className="flex flex-col items-center mt-10 z-10">
                        <div className="w-24 h-24 bg-white/10 rounded-3xl flex items-center justify-center mb-6 backdrop-blur-sm border border-white/20 shadow-2xl">
                            <IconShield className="w-12 h-12 text-white" />
                        </div>
                        <h1 className="text-4xl font-bold mb-2 tracking-wide">كاميرا آمنة</h1>
                        <p className="text-white/70 text-lg font-light">توثيق الكاميرات المنزلية عبر أبشر</p>
                    </div>

                    {/* Middle Card */}
                    <div className="w-full max-w-sm glass-card rounded-3xl p-8 text-center z-10 shadow-lg">
                        <h2 className="text-2xl font-bold mb-2">تسجيل الدخول</h2>
                        <p className="text-white/70 mb-8 text-sm">سجل دخولك بشكل آمن عبر منصة نفاذ</p>

                        <button 
                            onClick={handleLogin}
                            className="w-full bg-white text-[#115e47] font-bold py-4 rounded-xl flex items-center justify-center gap-3 hover:bg-gray-100 transition-all transform active:scale-95 shadow-lg"
                        >
                            {loading ? (
                                <span className="animate-spin text-2xl">↻</span>
                            ) : (
                                <>
                                    <span className="text-lg">الدخول عبر نفاذ</span>
                                    <IconShield className="w-6 h-6" /> 
                                </>
                            )}
                        </button>

                        <div className="w-full h-[1px] bg-white/20 my-6"></div>

                        <div className="text-sm text-white/60 mb-2">مرتبط بـ:</div>
                        <div className="flex justify-center gap-3">
                             <div className="bg-white/10 px-4 py-2 rounded-lg text-xs font-bold border border-white/10">أبشر</div>
                             <div className="bg-white/10 px-4 py-2 rounded-lg text-xs font-bold border border-white/10">نفاذ</div>
                        </div>
                    </div>

                    {/* Background Decorative Circles */}
                    <div className="absolute top-[-10%] left-[-10%] w-64 h-64 bg-green-500/20 rounded-full blur-3xl pointer-events-none"></div>
                    <div className="absolute bottom-[-10%] right-[-10%] w-80 h-80 bg-green-900/40 rounded-full blur-3xl pointer-events-none"></div>
                </div>
            );
// --- Screen 2: Home Screen (Matching the Video 00:03) ---
           // --- Screen 2: Home Screen (Modified with Delete Logic) ---
            const HomeScreen = () => {
                
                // دالة منطق الحذف الجديدة
                const handleDelete = (id, name) => {
                    if(confirm(`هل أنت متأكد من حذف "${name}"؟`)) {
                        // حذف الكاميرا من القائمة في الواجهة
                        const updatedCameras = cameras.filter(cam => cam.id !== id);
                        setCameras(updatedCameras);
                        
                        // إرسال أمر الحذف لبايثون
                        callPython('delete_camera', id);
                        showStatus("تم حذف الكاميرا بنجاح");
                    }
                };

                return (
                    <div className="min-h-screen bg-[#f8f9fa] pb-20">
                        {/* Header Section */}
                        <div className="bg-[#115e47] text-white pt-6 pb-12 px-5 rounded-b-[2.5rem] shadow-lg relative z-0">
                            <div className="flex justify-between items-center mb-6">
                                <div className="flex items-center gap-2">
                                    <IconCamera className="w-6 h-6" />
                                    <span className="text-xl font-bold">كاميراتي</span>
                                </div>
                                <div className="flex gap-3">
                                    <button onClick={() => setScreen('notifications')} className="p-2 bg-white/10 rounded-xl hover:bg-white/20 relative transition-colors">
                                        <IconBell className="w-6 h-6" />
                                        <span className="absolute top-2 right-2 w-2 h-2 bg-red-500 rounded-full border border-[#115e47]"></span>
                                    </button>
                                    <button onClick={() => setScreen('settings')} className="p-2 bg-white/10 rounded-xl hover:bg-white/20 transition-colors">
                                        <IconSettings className="w-6 h-6" />
                                    </button>
                                </div>
                            </div>

                            <div className="flex items-center gap-4 mb-4">
                                <div className="w-14 h-14 bg-white/20 rounded-full flex items-center justify-center text-2xl border-2 border-white/30 backdrop-blur-md">👤</div>
                                <div>
                                    <p className="text-sm text-white/80 font-light">مرحباً،</p>
                                    <h2 className="text-xl font-bold">عبدالله محمد</h2>
                                </div>
                            </div>
                        </div>

                        <div className="px-5 -mt-8 relative z-10">
                            {/* Add Camera Button */}
                            <button 
                                onClick={() => setScreen('addCamera')}
                                className="w-full bg-gradient-to-r from-[#115e47] to-[#167a5c] text-white py-4 rounded-2xl shadow-lg flex items-center justify-center gap-2 font-bold hover:shadow-xl transition-all active:scale-[0.98] mb-6"
                            >
                                <div className="bg-white/20 p-1 rounded-lg"><IconPlus className="w-5 h-5" /></div>
                                إضافة كاميرا جديدة
                            </button>

                            {/* Camera List */}
                            <div className="flex justify-between items-end mb-4 px-1">
                                <h3 className="font-bold text-gray-800 text-lg">كاميراتي المسجلة</h3>
                                <span className="text-xs text-gray-500">{cameras.length} كاميرات</span>
                            </div>

                            <div className="space-y-4">
                                {cameras.map((cam) => (
                                    <div key={cam.id} className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition-shadow">
                                        <div className="flex justify-between items-start mb-4">
                                            <div className="flex gap-4">
                                                <div className="w-12 h-12 rounded-2xl bg-[#e6f6f0] flex items-center justify-center text-absher-green">
                                                    <IconCamera className="w-6 h-6" />
                                                </div>
                                                <div>
                                                    <h4 className="font-bold text-gray-800 text-base">{cam.name}</h4>
                                                    <div className="flex items-center gap-2 mt-1">
                                                        <span className="flex items-center gap-1 text-[10px] text-gray-500 bg-gray-100 px-2 py-0.5 rounded-full">
                                                            <span className="w-1.5 h-1.5 rounded-full bg-green-500"></span>
                                                            {cam.status}
                                                        </span>
                                                        {cam.isLive && (
                                                            <span className="flex items-center gap-1 text-[10px] text-red-600 bg-red-50 px-2 py-0.5 rounded-full border border-red-100">
                                                                <span className="animate-pulse">●</span> بث مباشر
                                                            </span>
                                                        )}
                                                    </div>
                                                </div>
                                            </div>
                                        </div>

                                        {/* Action Buttons (Updated with Delete) */}
                                        <div className="flex gap-2">
                                            <button 
                                                onClick={() => { callPython('view_camera', cam.name); setScreen('live'); }}
                                                className="flex-1 bg-[#115e47] text-white py-2.5 rounded-xl text-sm font-bold hover:bg-[#0d4a38] transition-colors flex items-center justify-center gap-2 shadow-sm"
                                            >
                                                <IconEye className="w-4 h-4" /> عرض
                                            </button>
                                            
                                            <button className="w-12 bg-gray-50 text-gray-600 border border-gray-200 rounded-xl flex items-center justify-center hover:bg-gray-100 transition-colors">
                                                <IconSettings className="w-5 h-5" />
                                            </button>

                                            {/* زر الحذف الجديد */}
                                            <button 
                                                onClick={() => handleDelete(cam.id, cam.name)}
                                                className="w-12 bg-red-50 text-red-500 border border-red-100 rounded-xl flex items-center justify-center hover:bg-red-100 transition-colors"
                                            >
                                                <IconTrash className="w-5 h-5" />
                                            </button>
                                        </div>
                                    </div>
                                ))}
                            </div>
                        </div>
                    </div>
                );
            };
// --- Screen 3: Live View (Dark Mode) ---
            const LiveScreen = () => (
                <div className="min-h-screen bg-black flex flex-col text-white">
                    {/* Header Overlay */}
                    <div className="bg-black/80 p-4 flex justify-between items-center backdrop-blur-md sticky top-0 z-10">
                        <button onClick={() => setScreen('home')} className="p-2 bg-white/10 rounded-full hover:bg-white/20">
                            <span className="text-xl rotate-180 block">➜</span>
                        </button>
                        <div className="text-center">
                            <h2 className="font-bold text-sm">كاميرا المدخل</h2>
                            <span className="text-[10px] text-green-400 flex items-center justify-center gap-1">
                                <span className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse"></span> متصل
                            </span>
                        </div>
                        <div className="bg-red-600 px-3 py-1 rounded-md flex items-center gap-1">
                            <span className="w-2 h-2 bg-white rounded-full animate-pulse"></span>
                            <span className="text-xs font-bold tracking-wider">LIVE</span>
                        </div>
                    </div>

                    {/* Video Placeholder */}
                    <div className="flex-1 flex items-center justify-center bg-[#0a0a0a] relative group">
                        <div className="absolute inset-0 flex items-center justify-center opacity-30 group-hover:opacity-100 transition-opacity">
                            <IconCamera className="w-20 h-20 text-white/50" />
                        </div>
                        <p className="absolute bottom-10 text-white/30 font-mono text-xs">REC • 00:14:35 • 1080p</p>
                    </div>

                    {/* Controls */}
                    <div className="bg-[#111] p-6 rounded-t-3xl">
                        <div className="flex justify-center gap-6 mb-8">
                            <button className="w-14 h-14 bg-[#222] rounded-full flex items-center justify-center hover:bg-[#333] transition-colors"><span className="text-xl">📸</span></button>
                            <button className="w-16 h-16 bg-white text-black rounded-full flex items-center justify-center hover:bg-gray-200 transition-colors shadow-lg shadow-white/10"><span className="text-2xl">❚❚</span></button>
                            <button className="w-14 h-14 bg-[#222] rounded-full flex items-center justify-center hover:bg-[#333] transition-colors"><span className="text-xl">🔊</span></button>
                        </div>
                        <button className="w-full bg-red-600/90 hover:bg-red-600 py-4 rounded-xl text-white font-bold flex items-center justify-center gap-2 shadow-lg shadow-red-900/20 transition-all">
                            ⚠️ إبلاغ عن حالة طارئة
                        </button>
                    </div>
                </div>
            );

            // --- Screen 4: Add Camera (Progress Steps) ---
            // --- Screen 4: Add Camera (Functional Version) ---
            // --- Screen 4: Add Camera (Modified with Barcode Logic) ---
            const AddCameraScreen = () => {
                const [newName, setNewName] = useState('');
                const [newSN, setNewSN] = useState('');
                const [isScanning, setIsScanning] = useState(false); // حالة للمسح

                // دالة محاكاة مسح الباركود
                const handleScanBarcode = () => {
                    setIsScanning(true);
                    showStatus("جاري مسح الباركود...");
                    
                    // محاكاة تأخير الكاميرا (1.5 ثانية)
                    setTimeout(() => {
                        const randomSN = "SN-" + Math.floor(100000 + Math.random() * 900000);
                        setNewSN(randomSN);
                        setIsScanning(false);
                        showStatus("تم قراءة الباركود بنجاح!");
                    }, 1500);
                };

                // دالة الحفظ
                const handleAddCamera = () => {
                    if (!newName) {
                        alert("يرجى إدخال اسم الكاميرا");
                        return;
                    }

                    const newCameraItem = {
                        id: Date.now(),
                        name: newName,
                        status: 'قيد التحقق',
                        type: 'لاسلكية',
                        isLive: false
                    };

                    setCameras([...cameras, newCameraItem]);
                    callPython('add_new_camera', JSON.stringify({ ...newCameraItem, sn: newSN }));
                    callPython('simulate_verification');
                    showStatus("تم إضافة الكاميرا بنجاح");
                    setScreen('home');
                };

                return (
                    <div className="min-h-screen bg-gray-50">
                        <div className="bg-[#115e47] p-6 pb-10 text-white rounded-b-3xl shadow-lg">
                            <div className="flex items-center gap-3">
                                <button onClick={() => setScreen('home')} className="p-2 bg-white/10 rounded-lg"><span className="rotate-180 block">➜</span></button>
                                <h2 className="text-lg font-bold">إضافة جهاز جديد</h2>
                            </div>
                        </div>

                        <div className="px-5 -mt-6">
                            <div className="bg-white rounded-2xl p-6 shadow-md mb-6">
                                <div className="flex justify-between text-xs text-gray-500 mb-2">
                                    <span>الخطوة 1 من 3</span>
                                    <span className="text-[#115e47] font-bold">30%</span>
                                </div>
                                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                                    <div className="h-full w-1/3 bg-[#115e47] rounded-full"></div>
                                </div>
                            </div>

                            <div className="space-y-4">
                                <div>
                                    <label className="block text-sm font-bold text-gray-700 mb-2">اسم الكاميرا</label>
                                    <input 
                                        type="text" 
                                        value={newName}
                                        onChange={(e) => setNewName(e.target.value)}
                                        placeholder="مثال: كاميرا السور الخارجي" 
                                        className="w-full p-4 bg-white border border-gray-200 rounded-xl focus:outline-none focus:border-[#115e47] focus:ring-1 focus:ring-[#115e47]" 
                                    />
                                </div>
                                <div>
                                    <label className="block text-sm font-bold text-gray-700 mb-2">الرقم التسلسلي (S/N)</label>
                                    <div className="relative">
                                        <input 
                                            type="text" 
                                            value={newSN}
                                            onChange={(e) => setNewSN(e.target.value)}
                                            placeholder="امسح الباركود أو أدخل الرقم" 
                                            className="w-full p-4 pl-12 bg-white border border-gray-200 rounded-xl focus:outline-none focus:border-[#115e47]" 
                                        />
                                        
                                        {/* أيقونة الباركود التفاعلية */}
                                        <button 
                                            onClick={handleScanBarcode}
                                            disabled={isScanning}
                                            className={`absolute left-3 top-3 p-1.5 rounded-lg transition-all ${isScanning ? 'bg-green-100 text-green-600 animate-pulse' : 'bg-gray-100 text-gray-500 hover:bg-gray-200'}`}
                                        >
                                            <IconCamera className="w-6 h-6" />
                                        </button>
                                    </div>
                                    <p className="text-[10px] text-gray-400 mt-2 mr-1">
                                        * اضغط على أيقونة الكاميرا لمسح الباركود تلقائياً
                                    </p>
                                </div>

                                <button onClick={handleAddCamera} className="w-full bg-[#115e47] text-white py-4 rounded-xl font-bold mt-4 shadow-lg hover:shadow-xl transition-all">
                                    متابعة والتحقق
                                </button>
                            </div>
                        </div>
                    </div>
                );
            };
            // --- Screen 5: Delegates Management (إدارة التفويضات) ---
            // --- Screen 5: Delegates Management (تفاعلية بالكامل) ---
            const DelegatesScreen = () => {
                // بيانات تجريبية أولية
                const [delegates, setDelegates] = useState([
                    { id: 1, name: 'سارة أحمد', relation: 'زوجة', status: 'نشط' },
                    { id: 2, name: 'محمد علي', relation: 'سائق', status: 'مؤقت' }
                ]);

                // حالات للتحكم في النافذة المنبثقة (Modal)
                const [isModalOpen, setIsModalOpen] = useState(false);
                const [newName, setNewName] = useState('');
                const [newRelation, setNewRelation] = useState('');

                // دالة الحذف
                const handleDelete = (id) => {
                    // حذف من الواجهة فوراً
                    const updatedList = delegates.filter(d => d.id !== id);
                    setDelegates(updatedList);
                    // إرسال أمر للبايثون للتحديث في الخلفية
                    callPython('delete_delegate', id);
                    showStatus("تم حذف المفوض بنجاح");
                };

                // دالة الإضافة
                const handleAddDelegate = () => {
                    if (!newName || !newRelation) {
                        alert("يرجى تعبئة جميع البيانات");
                        return;
                    }

                    const newDelegate = {
                        id: Date.now(), // إنشاء ID عشوائي
                        name: newName,
                        relation: newRelation,
                        status: 'نشط'
                    };

                    setDelegates([...delegates, newDelegate]);
                    callPython('add_delegate', JSON.stringify(newDelegate)); // إرسال للبايثون
                    
                    // تنظيف وإغلاق النافذة
                    setNewName('');
                    setNewRelation('');
                    setIsModalOpen(false);
                    showStatus("تمت إضافة المفوض الجديد");
                };

                return (
                    <div className="min-h-screen bg-gray-50 relative">
                        {/* Header */}
                        <div className="bg-[#115e47] p-6 pb-12 text-white rounded-b-[2.5rem] shadow-lg">
                            <div className="flex items-center gap-3">
                                <button onClick={() => setScreen('home')} className="p-2 bg-white/10 rounded-xl hover:bg-white/20 transition-all">
                                    <span className="rotate-180 block text-lg">➜</span>
                                </button>
                                <h2 className="text-xl font-bold">إدارة التفويضات</h2>
                            </div>
                        </div>

                        <div className="px-5 -mt-8 relative z-10">
                            {/* زر إضافة مفوض يفتح النافذة */}
                            <button 
                                onClick={() => setIsModalOpen(true)}
                                className="w-full bg-white p-4 rounded-2xl shadow-md border border-gray-100 flex items-center justify-center gap-2 mb-6 hover:bg-gray-50 transition-all text-[#115e47] font-bold"
                            >
                                <div className="bg-[#e6f6f0] p-1.5 rounded-lg">
                                    <IconPlus className="w-5 h-5" />
                                </div>
                                إضافة مفوض جديد
                            </button>

                            {/* القائمة */}
                            <h3 className="font-bold text-gray-800 text-lg mb-3 px-1">المفوضين الحاليين ({delegates.length})</h3>
                            <div className="space-y-3 pb-20">
                                {delegates.length === 0 ? (
                                    <div className="text-center text-gray-400 py-10">لا يوجد مفوضين حالياً</div>
                                ) : delegates.map((user) => (
                                    <div key={user.id} className="bg-white p-4 rounded-2xl shadow-sm border border-gray-100 flex justify-between items-center animate-[fadeIn_0.3s_ease-out]">
                                        <div className="flex items-center gap-3">
                                            <div className="w-10 h-10 rounded-full bg-gray-100 flex items-center justify-center text-gray-500 text-lg border border-gray-200">
                                                👤
                                            </div>
                                            <div>
                                                <h4 className="font-bold text-gray-800 text-sm">{user.name}</h4>
                                                <div className="flex items-center gap-2">
                                                    <span className="text-xs text-gray-500">{user.relation}</span>
                                                    <span className={`text-[10px] px-2 py-0.5 rounded-full ${user.status === 'نشط' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'}`}>
                                                        {user.status}
                                                    </span>
                                                </div>
                                            </div>
                                        </div>
                                        <button 
                                            onClick={() => handleDelete(user.id)}
                                            className="text-red-500 text-xs font-bold px-3 py-1 bg-red-50 rounded-lg hover:bg-red-100 transition-colors"
                                        >
                                            حذف
                                        </button>
                                    </div>
                                ))}
                            </div>
                        </div>

                        {/* --- نافذة منبثقة للإضافة (Modal) --- */}
                        {isModalOpen && (
                            <div className="absolute inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
                                <div className="bg-white w-full max-w-sm rounded-3xl p-6 shadow-2xl animate-[slideUp_0.2s_ease-out]">
                                    <h3 className="text-xl font-bold text-[#115e47] mb-4 text-center">بيانات المفوض الجديد</h3>
                                    
                                    <div className="space-y-4">
                                        <div>
                                            <label className="block text-sm text-gray-600 mb-1">الاسم الثلاثي</label>
                                            <input 
                                                type="text" 
                                                value={newName}
                                                onChange={(e) => setNewName(e.target.value)}
                                                className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl focus:border-[#115e47] outline-none text-right"
                                                placeholder="مثال: خالد عبدالله"
                                            />
                                        </div>
                                        <div>
                                            <label className="block text-sm text-gray-600 mb-1">صلة القرابة / الصفة</label>
                                            <select 
                                                value={newRelation}
                                                onChange={(e) => setNewRelation(e.target.value)}
                                                className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl focus:border-[#115e47] outline-none text-right"
                                            >
                                                <option value="">اختر الصفة...</option>
                                                <option value="زوج/زوجة">زوج/زوجة</option>
                                                <option value="ابن/ابنة">ابن/ابنة</option>
                                                <option value="اخ">اخ</option>
                                                <option value="اخت">اخت </option>
                                                <option value="آخر">آخر</option>
                                            </select>
                                        </div>
                                        
                                        <div className="flex gap-3 mt-6">
                                            <button onClick={handleAddDelegate} className="flex-1 bg-[#115e47] text-white py-3 rounded-xl font-bold hover:bg-[#0e4d3a]">إضافة</button>
                                            <button onClick={() => setIsModalOpen(false)} className="flex-1 bg-gray-100 text-gray-600 py-3 rounded-xl font-bold hover:bg-gray-200">إلغاء</button>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                );
            };
            // --- Screen 6: Settings Screen (تصميم مطابق للصورة وتفاعلي) ---
            const SettingsScreen = () => {
                // State للإعدادات التفاعلية
                const [motionAlerts, setMotionAlerts] = useState(true);
                const [twoFactor, setTwoFactor] = useState(false);
                const [storageUsed, setStorageUsed] = useState(2.3); // GB

                // دالة لتغيير الإعدادات وحفظها عبر بايثون
                const toggleSetting = (settingName, currentValue, setter) => {
                    const newValue = !currentValue;
                    setter(newValue);
                    callPython('update_setting', JSON.stringify({ key: settingName, value: newValue }));
                    showStatus(`تم ${newValue ? 'تفعيل' : 'إيقاف'} ${settingName}`);
                };

                // دالة تسجيل الخروج
                const handleLogout = () => {
                    if(confirm("هل أنت متأكد من تسجيل الخروج؟")) {
                        callPython('logout');
                        setScreen('login');
                    }
                };

                // مكوّن فرعي لسطر الإعدادات (لتنظيم الكود)
                const SettingItem = ({ label, onClick, isDestructive, hasToggle, toggleValue, onToggle }) => (
                    <div 
                        onClick={hasToggle ? () => onToggle() : onClick}
                        className={`flex justify-between items-center p-4 border-b border-gray-50 last:border-0 cursor-pointer hover:bg-gray-50 transition-colors ${isDestructive ? 'text-red-500' : 'text-gray-700'}`}
                    >
                        <span className="font-bold text-sm">{label}</span>
                        
                        {hasToggle ? (
                            // زر التبديل (Switch)
                            <div className={`w-11 h-6 flex items-center rounded-full p-1 duration-300 ease-in-out ${toggleValue ? 'bg-[#115e47]' : 'bg-gray-300'}`}>
                                <div className={`bg-white w-4 h-4 rounded-full shadow-md transform duration-300 ease-in-out ${toggleValue ? '-translate-x-5' : 'translate-x-0'}`}></div>
                            </div>
                        ) : (
                            // سهم للتنقل
                            !isDestructive && <IconChevronLeft className="w-5 h-5 text-gray-300" />
                        )}
                    </div>
                );

                return (
                    <div className="min-h-screen bg-[#f3f4f6] pb-10">
                        {/* Header */}
                        <div className="bg-[#115e47] p-6 pb-8 text-white rounded-b-3xl shadow-lg mb-6">
                            <div className="flex items-center gap-3">
                                <button onClick={() => setScreen('home')} className="p-2 bg-white/10 rounded-xl hover:bg-white/20">
                                    <span className="rotate-180 block text-lg">➜</span>
                                </button>
                                <h2 className="text-xl font-bold">الإعدادات</h2>
                            </div>
                        </div>

                        <div className="px-4 space-y-4 -mt-4 relative z-10">
                            
                            {/* Card 1: Account */}
                            <div className="bg-white rounded-2xl shadow-sm overflow-hidden">
                                <div className="p-4 border-b border-gray-100 flex items-center gap-2">
                                    <IconUserCircle className="w-5 h-5 text-gray-500" />
                                    <h3 className="font-bold text-gray-800">الحساب</h3>
                                </div>
                                <div>
                                    <SettingItem label="معلومات الهوية" onClick={() => showStatus("جاري جلب البيانات من نفاذ...")} />
                                    <SettingItem label="تسجيل الخروج" isDestructive onClick={handleLogout} />
                                </div>
                            </div>

                            {/* Card 2: Notifications */}
                            <div className="bg-white rounded-2xl shadow-sm overflow-hidden">
                                <div className="p-4 border-b border-gray-100 flex items-center gap-2">
                                    <IconBell className="w-5 h-5 text-yellow-500" />
                                    <h3 className="font-bold text-gray-800">الإشعارات</h3>
                                </div>
                                <div>
                                    <SettingItem 
                                        label="تنبيهات الحركة" 
                                        hasToggle 
                                        toggleValue={motionAlerts} 
                                        onToggle={() => toggleSetting('تنبيهات الحركة', motionAlerts, setMotionAlerts)} 
                                    />
                                    {/* هنا الربط الفعلي مع صفحة التفويضات التي أنشأناها سابقاً */}
                                    <SettingItem label="التفويضات" onClick={() => setScreen('delegates')} />
                                </div>
                            </div>

                            {/* Card 3: Security */}
                            <div className="bg-white rounded-2xl shadow-sm overflow-hidden">
                                <div className="p-4 border-b border-gray-100 flex items-center gap-2">
                                    <IconLock className="w-5 h-5 text-blue-500" />
                                    <h3 className="font-bold text-gray-800">الأمان والخصوصية</h3>
                                </div>
                                <div>
                                    <SettingItem 
                                        label="التحقق بخطوتين" 
                                        hasToggle 
                                        toggleValue={twoFactor} 
                                        onToggle={() => toggleSetting('التحقق بخطوتين', twoFactor, setTwoFactor)} 
                                    />
                                    <SettingItem label="سجل النشاط" onClick={() => callPython('get_activity_log')} />
                                </div>
                            </div>

                            {/* Card 4: Cloud Storage */}
                            <div className="bg-white rounded-2xl shadow-sm p-5">
                                <div className="flex items-center gap-2 mb-4">
                                    <IconCloud className="w-5 h-5 text-gray-600" />
                                    <h3 className="font-bold text-gray-800">التخزين السحابي</h3>
                                </div>
                                
                                <div className="flex justify-between text-xs text-gray-500 mb-2 font-bold">
                                    <span>المساحة المستخدمة: {storageUsed}GB</span>
                                    <span>5GB</span>
                                </div>
                                
                                {/* Progress Bar */}
                                <div className="h-3 bg-gray-100 rounded-full overflow-hidden mb-6">
                                    <div 
                                        className="h-full bg-[#115e47] rounded-full transition-all duration-1000" 
                                        style={{ width: `${(storageUsed / 5) * 100}%` }}
                                    ></div>
                                </div>

                                {/* Upgrade Button */}
                                <button onClick={()=> showStatus("سيتم تحويلك لصفحة الاشتراكات")} className="w-full bg-[#1da66c] hover:bg-[#115e47] text-white py-3 rounded-xl font-bold transition-colors flex items-center justify-center gap-2 shadow-lg shadow-green-900/10">
                                    <span className="text-xl">⬆</span> ترقية الباقة
                                </button>
                            </div>

                             <div className="text-center text-xs text-gray-400 py-4">
                                الإصدار 1.0.2 - Kamerati Security
                            </div>
                        </div>
                    </div>
                );
            };
            // --- Screen 7: Notifications Screen (شاشة الإشعارات) ---
            const NotificationsScreen = () => {
                // بيانات تجريبية للإشعارات
                const [notifs, setNotifs] = useState([
                    { id: 1, type: 'critical', title: 'رصد حركة عند الباب الرئيسي', time: 'الآن', read: false },
                    { id: 2, type: 'warning', title: 'تم فتح الكاميرا الخارجية', time: 'منذ 15 دقيقة', read: false },
                    { id: 3, type: 'info', title: 'تم تسجيل الدخول بنجاح', time: 'منذ ساعة', read: true },
                    { id: 4, type: 'system', title: 'تم تحديث النظام تلقائياً', time: 'أمس', read: true },
                ]);

                // دالة لحذف الكل
                const clearAll = () => {
                    setNotifs([]);
                    callPython('clear_notifications');
                    showStatus("تم مسح جميع الإشعارات");
                };

                // دالة لتعليم الإشعار كمقروء
                const markAsRead = (id) => {
                    setNotifs(notifs.map(n => n.id === id ? { ...n, read: true } : n));
                };

                // تحديد أيقونة ولون حسب نوع الإشعار
                const getIcon = (type) => {
                    switch(type) {
                        case 'critical': return <div className="p-2 bg-red-100 text-red-600 rounded-full"><IconBell className="w-5 h-5 animate-pulse" /></div>;
                        case 'warning': return <div className="p-2 bg-yellow-100 text-yellow-600 rounded-full"><IconCamera className="w-5 h-5" /></div>;
                        case 'system': return <div className="p-2 bg-blue-100 text-blue-600 rounded-full"><IconSettings className="w-5 h-5" /></div>;
                        default: return <div className="p-2 bg-gray-100 text-gray-600 rounded-full"><IconShield className="w-5 h-5" /></div>;
                    }
                };

                return (
                    <div className="min-h-screen bg-gray-50">
                        {/* Header */}
                        <div className="bg-[#115e47] p-6 pb-8 text-white rounded-b-3xl shadow-lg mb-4 sticky top-0 z-20">
                            <div className="flex justify-between items-center">
                                <div className="flex items-center gap-3">
                                    <button onClick={() => setScreen('home')} className="p-2 bg-white/10 rounded-xl hover:bg-white/20">
                                        <span className="rotate-180 block text-lg">➜</span>
                                    </button>
                                    <h2 className="text-xl font-bold">الإشعارات</h2>
                                </div>
                                {notifs.length > 0 && (
                                    <button onClick={clearAll} className="text-xs bg-white/20 px-3 py-1.5 rounded-lg hover:bg-white/30 transition-colors">
                                        مسح الكل
                                    </button>
                                )}
                            </div>
                        </div>

                        {/* Notifications List */}
                        <div className="px-4 pb-10 space-y-3">
                            {notifs.length === 0 ? (
                                <div className="flex flex-col items-center justify-center pt-20 text-gray-400 opacity-70">
                                    <IconBell className="w-16 h-16 mb-4 text-gray-300" />
                                    <p>لا توجد إشعارات جديدة</p>
                                </div>
                            ) : (
                                notifs.map((item) => (
                                    <div 
                                        key={item.id} 
                                        onClick={() => markAsRead(item.id)}
                                        className={`p-4 rounded-2xl flex items-start gap-4 transition-all cursor-pointer border ${item.read ? 'bg-white border-gray-100' : 'bg-green-50 border-green-100 shadow-sm'}`}
                                    >
                                        {/* Icon Box */}
                                        <div className="mt-1">
                                            {getIcon(item.type)}
                                        </div>

                                        {/* Content */}
                                        <div className="flex-1">
                                            <div className="flex justify-between items-start">
                                                <h4 className={`text-sm ${item.read ? 'font-medium text-gray-700' : 'font-bold text-gray-900'}`}>
                                                    {item.title}
                                                </h4>
                                                {!item.read && <span className="w-2 h-2 bg-red-500 rounded-full mt-1.5"></span>}
                                            </div>
                                            <p className="text-xs text-gray-400 mt-1 flex items-center gap-1">
                                                <span>⏱</span> {item.time}
                                            </p>
                                        </div>
                                    </div>
                                ))
                            )}
                        </div>
                    </div>
                );
            };
            // --- Main Render Logic ---
            // --- Main Render Logic ---
            const renderScreen = () => {
                switch(screen) {
                    case 'login': return <LoginScreen />;
                    case 'home': return <HomeScreen />;
                    case 'live': return <LiveScreen />;
                    case 'addCamera': return <AddCameraScreen />;
                    case 'delegates': return <DelegatesScreen />;
                    case 'settings': return <SettingsScreen />;
                    case 'notifications': return <NotificationsScreen />; // <--- تم التحديث
                    default: return <HomeScreen />;
                }
            };

            return (
                <div className="max-w-md mx-auto min-h-screen bg-white shadow-2xl overflow-hidden relative">
                    {renderScreen()}
                </div>
            );
        };

        const root = ReactDOM.createRoot(document.getElementById('root'));
        root.render(<App />);
    </script>

    <script>
        function showStatus(message) {
            const bar = document.getElementById('status-bar');
            bar.innerText = message;
            bar.style.display = 'block';
            bar.style.animation = 'none';
            bar.offsetHeight; /* trigger reflow */
            bar.style.animation = 'slideUp 0.3s ease-out';

            setTimeout(() => {
                bar.style.display = 'none';
            }, 3000);
        }
    </script>
</body>
</html>
"""


# --- 4. Python Backend Logic ---
class Api:
    def __init__(self):
        self._window = None

    def set_window(self, window):
        self._window = window

    def connect_to_absher_rest_api(self, user_id):

        import json

        endpoint = "https://api.absher.sa/v2/verification/camera-auth"
        headers = {
            "Authorization": "Bearer <ACCESS_TOKEN_FROM_NAFATH>",
            "Content-Type": "application/json",
            "User-Agent": "Kamerati-App/1.0"
        }
        payload = {
            "national_id": user_id,
            "service_type": "home_security",
            "request_timestamp": time.time()
        }

        # في الواقع يتم تنفيذ الكود التالي:
        # response = requests.post(endpoint, headers=headers, json=payload)
        # if response.status_code == 200:
        #     return response.json()

        print(f"[REST API LOG] Sending Request to: {endpoint}")
        print(f"[REST API LOG] Payload: {json.dumps(payload)}")
        return {"status": "success", "message": "Simulated connection only"}

    def handle_action(self, action, payload):
        print(f"Action received: {action} with payload: {payload}")

        if action == 'login_attempt':
            threading.Thread(target=self._simulate_login_process).start()

        elif action == 'simulate_verification':
            self._window.evaluate_js('showStatus("جاري التحقق من الجهاز عبر أبشر...")')
            self.connect_to_absher_rest_api("1234567890")

        # --- التعامل مع المفوضين (Delegates) ---
        elif action == 'add_delegate':
            print(f"✅ Delegate Added: {payload}")

        elif action == 'delete_delegate':
            print(f"🗑️ Delegate Deleted: ID {payload}")

        # --- التعامل مع الكاميرات (الكود الجديد) ---
        elif action == 'add_new_camera':
            import json
            cam_data = json.loads(payload)
            print(f"📷 New Camera Added: {cam_data['name']} (S/N: {cam_data.get('sn')})")
            # يمكنك هنا إضافة كود لحفظ الكاميرا في قاعدة البيانات

        elif action == 'delete_camera':
            print(f"🗑️ Camera Deleted: ID {payload}")
            # يمكنك هنا إضافة كود لحذف الكاميرا من قاعدة البيانات

        # --- إعدادات أخرى ---
        elif action == 'logout':
            print("🔑 User logged out.")

        elif action == 'update_setting':
            import json
            data = json.loads(payload)
            print(f"⚙️ Setting Updated: {data['key']} -> {data['value']}")

        elif action == 'get_activity_log':
            self._window.evaluate_js('showStatus("تم تحديث سجل النشاط")')
            print("📋 Activity Log Requested")

        elif action == 'clear_notifications':
            print("🔔 Notifications Cleared.")

        elif action == 'view_camera':
            print(f"👁️ Viewing Camera: {payload}")
    def _simulate_login_process(self):
        steps = [
            "جاري الاتصال بـ نفاذ...",
            "التحقق من الهوية الرقمية...",
            "جاري جلب بيانات الكاميرات من المركز الوطني...",
            "تم تسجيل الدخول بنجاح"
        ]
        for step in steps:
            if self._window:
                self._window.evaluate_js(f'showStatus("{step}")')
            time.sleep(1.2)


# --- 5. Main Execution ---
if __name__ == '__main__':
    api = Api()
    window = webview.create_window(
        'Kamerati - Security App',
        html=html_content,
        js_api=api,
        width=420,  # عرض الجوال
        height=700,  # طول الجوال
        resizable=True,
        background_color='#115e47'  # لون الخلفية الأساسي أثناء التحميل
    )
    api.set_window(window)
    webview.start(debug=True)
