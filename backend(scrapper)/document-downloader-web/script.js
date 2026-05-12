let downloads = [];

// Încarcă descărcările salvate
window.addEventListener('DOMContentLoaded', () => {
    const saved = localStorage.getItem('downloads');
    if (saved) {
        downloads = JSON.parse(saved);
        renderDownloads();
    }
});

function getFileName(url) {
    try {
        const urlObj = new URL(url);
        let fileName = urlObj.pathname.split('/').pop();
        
        // Elimină parametrii din nume
        fileName = fileName.split('?')[0];
        
        // Dacă nu are extensie, încearcă să ghicești din URL
        if (fileName && !fileName.includes('.')) {
            // Verifică dacă URL-ul conține indicii despre tip
            if (url.includes('.pdf')) fileName += '.pdf';
            else if (url.includes('.doc')) fileName += '.doc';
            else if (url.includes('.docx')) fileName += '.docx';
            else if (url.includes('.xls')) fileName += '.xls';
            else if (url.includes('.xlsx')) fileName += '.xlsx';
            else if (url.includes('.zip')) fileName += '.zip';
            else if (url.includes('.jpg') || url.includes('.jpeg')) fileName += '.jpg';
            else if (url.includes('.png')) fileName += '.png';
            else if (url.includes('.gif')) fileName += '.gif';
            else if (url.includes('.mp4')) fileName += '.mp4';
            else if (url.includes('.mp3')) fileName += '.mp3';
            else fileName += '.pdf'; // default
        }
        
        if (!fileName || fileName === '' || fileName === '.pdf') {
            fileName = `document_${Date.now()}.pdf`;
        }
        
        return fileName;
    } catch {
        return `document_${Date.now()}.pdf`;
    }
}

async function downloadDocument() {
    const urlInput = document.getElementById('urlInput');
    const url = urlInput.value.trim();
    
    if (!url) {
        alert('Te rog introdu un link valid!');
        return;
    }

    const downloadBtn = document.getElementById('downloadBtn');
    const progressSection = document.getElementById('progressSection');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');

    try {
        downloadBtn.disabled = true;
        downloadBtn.textContent = 'Se descarcă...';
        progressSection.classList.remove('hidden');
        progressFill.style.width = '0%';
        progressText.textContent = 'Descărcare: 0%';

        // Simulăm progresul
        let progress = 0;
        const progressInterval = setInterval(() => {
            if (progress < 90) {
                progress += 10;
                progressFill.style.width = progress + '%';
                progressText.textContent = `Descărcare: ${progress}%`;
            }
        }, 200);

        let blob;
        try {
            // Încearcă descărcare directă
            const response = await fetch(url);
            if (!response.ok) throw new Error('Direct fetch failed');
            blob = await response.blob();
        } catch (directError) {
            // Dacă eșuează, încearcă cu proxy CORS
            try {
                const proxyUrl = `https://api.allorigins.win/raw?url=${encodeURIComponent(url)}`;
                const response = await fetch(proxyUrl);
                if (!response.ok) throw new Error('Proxy fetch failed');
                blob = await response.blob();
            } catch (proxyError) {
                // Dacă și proxy-ul eșuează, deschide direct link-ul
                clearInterval(progressInterval);
                progressSection.classList.add('hidden');
                
                const fileName = getFileName(url);
                const a = document.createElement('a');
                a.href = url;
                a.download = fileName;
                a.target = '_blank';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);

                // Salvează în listă
                const newDownload = {
                    id: Date.now().toString(),
                    name: fileName,
                    url: url,
                    date: new Date().toLocaleString('ro-RO'),
                    size: 'N/A'
                };

                downloads.unshift(newDownload);
                localStorage.setItem('downloads', JSON.stringify(downloads));
                renderDownloads();

                urlInput.value = '';
                alert(`Link deschis pentru descărcare: "${fileName}"`);
                return;
            }
        }

        clearInterval(progressInterval);
        progressFill.style.width = '100%';
        progressText.textContent = 'Descărcare: 100%';

        const fileName = getFileName(url);
        
        // Creează link pentru descărcare
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(downloadUrl);

        // Salvează în listă
        const newDownload = {
            id: Date.now().toString(),
            name: fileName,
            url: url,
            date: new Date().toLocaleString('ro-RO'),
            size: formatBytes(blob.size)
        };

        downloads.unshift(newDownload);
        localStorage.setItem('downloads', JSON.stringify(downloads));
        renderDownloads();

        urlInput.value = '';
        alert(`Documentul "${fileName}" a fost descărcat!`);

    } catch (error) {
        alert('Eroare la descărcare: ' + error.message);
    } finally {
        downloadBtn.disabled = false;
        downloadBtn.textContent = 'Descarcă';
        setTimeout(() => {
            progressSection.classList.add('hidden');
        }, 1000);
    }
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function renderDownloads() {
    const list = document.getElementById('downloadsList');
    const count = document.getElementById('count');
    
    count.textContent = downloads.length;

    if (downloads.length === 0) {
        list.innerHTML = '<p class="empty-text">Nu ai descărcat încă niciun document</p>';
        return;
    }

    list.innerHTML = downloads.map(item => `
        <div class="download-item">
            <div class="item-info">
                <div class="item-name">📄 ${item.name}</div>
                <div class="item-date">${item.date} • ${item.size}</div>
            </div>
            <div class="item-actions">
                <button class="action-btn" onclick="redownload('${item.url}', '${item.name}')" title="Descarcă din nou">
                    📥
                </button>
                <button class="action-btn" onclick="copyLink('${item.url}')" title="Copiază link">
                    📋
                </button>
                <button class="action-btn" onclick="deleteDownload('${item.id}')" title="Șterge">
                    🗑️
                </button>
            </div>
        </div>
    `).join('');
}

async function redownload(url, fileName) {
    try {
        let blob;
        try {
            const response = await fetch(url);
            blob = await response.blob();
        } catch {
            // Dacă eșuează, deschide direct
            const a = document.createElement('a');
            a.href = url;
            a.download = fileName;
            a.target = '_blank';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            alert('Link deschis pentru descărcare!');
            return;
        }
        
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = fileName;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(downloadUrl);
        alert('Document descărcat din nou!');
    } catch (error) {
        alert('Eroare la descărcare: ' + error.message);
    }
}

function copyLink(url) {
    navigator.clipboard.writeText(url).then(() => {
        alert('Link copiat în clipboard!');
    }).catch(() => {
        alert('Nu s-a putut copia link-ul');
    });
}

function deleteDownload(id) {
    if (confirm('Sigur vrei să ștergi acest document din listă?')) {
        downloads = downloads.filter(item => item.id !== id);
        localStorage.setItem('downloads', JSON.stringify(downloads));
        renderDownloads();
    }
}

// Enter pentru descărcare
document.getElementById('urlInput').addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        downloadDocument();
    }
});
