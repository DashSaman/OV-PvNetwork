import ModalOverlay from './ModalOverlay';
import { useState, useEffect } from 'react';
import apiClient from '../services/api';
import { useTranslation } from 'react-i18next';
import LoadingButton from './LoadingButton';
const SelectNodeForDownloadModal = ({
  user,
  onClose
}) => {
  const [nodes, setNodes] = useState([]);
  const [selectedNodeId, setSelectedNodeId] = useState('');
  const [isLoadingNodes, setIsLoadingNodes] = useState(true);
  const [isDownloading, setIsDownloading] = useState(false);
  const [error, setError] = useState('');
  const [nodesFailed, setNodesFailed] = useState(false);
  const {
    t
  } = useTranslation();
  useEffect(() => {
    const request = new AbortController();
    const fetchNodes = async () => {
      try {
        const response = await apiClient.get('/nodes/', { signal: request.signal });
        if (request.signal.aborted) return;
        if (response.data.success && Array.isArray(response.data.data)) {
          const available = response.data.data.filter(node => node.status);
          setNodes(available);
          if (available.length > 0) setSelectedNodeId(String(available[0].id));
        } else {
          setNodesFailed(true);
        }
      } catch {
        if (!request.signal.aborted) setNodesFailed(true);
      } finally {
        if (!request.signal.aborted) setIsLoadingNodes(false);
      }
    };
    fetchNodes();
    return () => request.abort();
  }, []);
  const handleDownload = async e => {
    e.preventDefault();
    if (isLoadingNodes || nodesFailed || !selectedNodeId || isDownloading) return;
    setError('');
    setIsDownloading(true);
    try {
      let downloadUrl;
      let downloadFileName;
      const selectedNode = nodes.find(n => String(n.id) === String(selectedNodeId));
      if (!selectedNode) throw new Error('Selected node not found.');
      downloadUrl = `/nodes/ovpn/${user.uuid}/${selectedNode.id}/`;
      downloadFileName = `${user.name}-${selectedNode.name}.ovpn`;
      const response = await apiClient.get(downloadUrl, {
        responseType: 'arraybuffer'
      });
      const contentType = response.headers['content-type'];
      if (contentType && contentType.includes('application/json')) {
        const decoder = new TextDecoder('utf-8');
        const jsonString = decoder.decode(new Uint8Array(response.data));
        const errorData = JSON.parse(jsonString);
        throw new Error(errorData.msg || 'An unknown error occurred on the server.');
      } else {
        const blob = new Blob([response.data], {
          type: contentType || 'application/octet-stream'
        });
        const url = window.URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.setAttribute('download', downloadFileName);
        document.body.appendChild(link);
        link.click();
        link.parentNode.removeChild(link);
        window.URL.revokeObjectURL(url);
        onClose();
      }
    } catch (err) {
      setError(err.message || `Failed to download config for user "${user.name}".`);
    } finally {
      setIsDownloading(false);
    }
  };
  if (!user) return null;
  return <ModalOverlay onClose={onClose} className="modal-overlay">
      <div className="modal">
        <div className="modal-header">
          <h3>{t('selectNodeForDownload', 'Select Source for')} {user.name}</h3>
          <button type="button" onClick={onClose} aria-label={t('close')} className="close-modal-btn">&times;</button>
        </div>
        <form onSubmit={handleDownload}>
          <div className="input-group">
            {nodes.length > 0 && <label htmlFor="node-select">{t('downloadSource', 'Download Source')}</label>}
            {isLoadingNodes ? <p role="status">{t("ui.f2d6d1cca604")}</p> : nodesFailed ? null : nodes.length === 0 ? <p role="status" className="node-list-empty">{t('noNodesAvailable', 'No nodes available for download.')}</p> : <select id="node-select" value={selectedNodeId} onChange={e => setSelectedNodeId(e.target.value)} style={{
            width: '100%',
            padding: '10px',
            backgroundColor: 'var(--background-secondary)',
            color: 'var(--text-primary)',
            border: '1px solid var(--border-color)',
            borderRadius: '8px'
          }} required>
                {nodes.map(node => <option key={node.id} value={String(node.id)}>
                    {node.name} ({node.address})
                  </option>)}
              </select>}
          </div>
          <div className="modal-footer">
            <button type="button" onClick={onClose} className="btn btn-secondary">{t('cancelButton')}</button>
            <LoadingButton isLoading={isDownloading} type="submit" className="btn btn-success" disabled={isLoadingNodes || nodes.length === 0}>
              {t('downloadButton', 'Download')}
            </LoadingButton>
          </div>
          {(error || nodesFailed) && <p className="error-message" role="alert">{error || t('downloadNodesFailed', 'Failed to load available nodes.')}</p>}
        </form>
      </div>
    </ModalOverlay>;
};
export default SelectNodeForDownloadModal;
