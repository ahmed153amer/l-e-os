// L-E-OS Firefox ESR low-RAM & 4 GB ROM tuning
// Strict cache & content-process caps keep Firefox usable on 1 GB RAM with zRAM.
lockPref("browser.cache.disk.enable", true);
lockPref("browser.cache.disk.capacity", 32768);
lockPref("browser.cache.disk.smart_size.enabled", false);
lockPref("browser.cache.memory.enable", true);
lockPref("browser.cache.memory.capacity", 65536);
pref("dom.ipc.processCount", 2);
pref("dom.ipc.processCount.webIsolated", 1);
pref("browser.sessionhistory.max_total_viewers", 1);
pref("browser.sessionstore.interval", 60000);
pref("browser.tabs.unloadOnLowMemory", true);
pref("toolkit.telemetry.enabled", false);
pref("datareporting.healthreport.uploadEnabled", false);
pref("browser.startup.homepage", "about:home");
pref("browser.newtabpage.activity-stream.feeds.topsites", false);
pref("browser.newtabpage.activity-stream.showSponsored", false);
