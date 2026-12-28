export async function api(url, options) {
    try {
        let response;
        try {
            response = await fetch(url, options);
        } catch {
            throw new Error("can't reach the server");
        } 
        const data = await response.json().catch(() => null);
        if (!response.ok) {
            const err = new Error(data?.error || `request failed (${response.status})`);
            err.status = response.status;
            throw err;
        }
        return data;
    } catch (err) {
        throw err;
    }
}