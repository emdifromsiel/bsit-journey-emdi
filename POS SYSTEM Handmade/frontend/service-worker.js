// In frontend/service-worker.js

const CACHE_NAME = 'kambingan-pos-v1';

// These are the files that make up your "app shell"
const APP_SHELL_FILES = [
    '/',
    '/index.html',
    '/admin',
    '/admin.html',
    '/style.css',
    '/main.js',
    '/admin.js',
    '/manifest.json',
    '/uploads/icon-192.png',
    '/uploads/icon-512.png'
];

// 1. Install Event: Save the app shell to the cache
self.addEventListener('install', (event) => {
    console.log('Service Worker: Installing...');
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then((cache) => {
                console.log('Service Worker: Caching app shell...');
                return cache.addAll(APP_SHELL_FILES);
            })
    );
});

// 2. Activate Event: Clean up old caches
self.addEventListener('activate', (event) => {
    console.log('Service Worker: Activating...');
    event.waitUntil(
        caches.keys().then((cacheNames) => {
            return Promise.all(
                cacheNames.map((cacheName) => {
                    // If this cache isn't our new one, delete it
                    if (cacheName !== CACHE_NAME) {
                        console.log('Service Worker: Clearing old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// 3. Fetch Event: Intercept network requests
self.addEventListener('fetch', (event) => {
    // We only care about GET requests
    if (event.request.method !== 'GET') {
        return;
    }
    
    // This is the core strategy:
    // Try to get the file from the network (internet) first.
    // If that fails (like when offline), try to get it from the cache.
    
    event.respondWith(
        fetch(event.request)
            .catch(() => {
                // Network failed, try the cache
                console.log(`Service Worker: Network failed, serving ${event.request.url} from cache.`);
                return caches.match(event.request);
            })
    );
});