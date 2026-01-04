document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const fileList = document.getElementById('file-list');
    const analyzeForm = document.getElementById('analyze-form');
    const resultsArea = document.getElementById('results-area');
    const loading = document.getElementById('loading');
    const resultsBody = document.getElementById('results-body');
    const thresholdInput = document.getElementById('threshold');
    
    // File handling
    let filesToUpload = new DataTransfer();

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('drag-over');
    });

    dropZone.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('drag-over');
        handleFiles(e.dataTransfer.files);
    });

    fileInput.addEventListener('change', (e) => {
        handleFiles(e.target.files);
    });

    function handleFiles(files) {
        for (let file of files) {
            filesToUpload.items.add(file);
        }
        fileInput.files = filesToUpload.files;
        updateFileList();
    }

    function updateFileList() {
        fileList.innerHTML = '';
        for (let i = 0; i < filesToUpload.files.length; i++) {
            const file = filesToUpload.files[i];
            const div = document.createElement('div');
            div.className = 'file-item';
            div.innerHTML = `
                <span>${file.name}</span>
                <i class="ph-bold ph-trash" style="cursor:pointer; color: var(--error);" onclick="removeFile(${i})"></i>
            `;
            fileList.appendChild(div);
        }
    }

    window.removeFile = (index) => {
        const dt = new DataTransfer();
        const files = filesToUpload.files;
        for (let i = 0; i < files.length; i++) {
            if (i !== index) dt.items.add(files[i]);
        }
        filesToUpload = dt;
        fileInput.files = filesToUpload.files;
        updateFileList();
    };

    // Form Submission
    analyzeForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const jobDesc = document.getElementById('job_description').value;
        const threshold = thresholdInput.value;

        if (!filesToUpload.files.length) {
            alert("Please upload at least one resume.");
            return;
        }

        if (!jobDesc) {
            alert("Please provide a job description.");
            return;
        }

        // Show loading, hide previous results
        resultsArea.classList.remove('hidden');
        loading.classList.remove('hidden');
        document.querySelector('.results-table-container').classList.add('hidden');
        resultsBody.innerHTML = '';

        const formData = new FormData();
        formData.append('job_description', jobDesc);
        formData.append('threshold', threshold);
        
        for (let i = 0; i < filesToUpload.files.length; i++) {
            formData.append('resumes', filesToUpload.files[i]);
        }

        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            loading.classList.add('hidden');
            document.querySelector('.results-table-container').classList.remove('hidden');

            if (response.ok) {
                renderResults(data.results);
            } else {
                alert(`Error: ${data.error}`);
            }

        } catch (err) {
            console.error(err);
            alert("An unexpected error occurred.");
            loading.classList.add('hidden');
        }
    });

    function renderResults(results) {
        if (!results || results.length === 0) {
            resultsBody.innerHTML = '<tr><td colspan="5" style="text-align:center;">No candidates found matching criteria.</td></tr>';
            return;
        }

        results.forEach((res, index) => {
            const tr = document.createElement('tr');
            
            const isEligible = res.eligible === "Yes";
            const scoreClass = isEligible ? 'score-high' : 'score-low';
            const icon = isEligible ? '<i class="ph-fill ph-check-circle" style="color:var(--success)"></i>' : '<i class="ph-fill ph-x-circle" style="color:var(--error)"></i>';

            tr.innerHTML = `
                <td>#${index + 1}</td>
                <td><strong>${res.name}</strong></td>
                <td><span class="score-badge ${scoreClass}">${res.match_score}%</span></td>
                <td style="color: var(--text-muted);">${res.email || 'N/A'}</td>
                <td>${icon} ${res.eligible}</td>
            `;
            resultsBody.appendChild(tr);
        });
    }
});
