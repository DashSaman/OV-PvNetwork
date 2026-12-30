import React from 'react';

const LoadingButton = ({ isLoading, disabled = false, type = 'button', onClick, className, children }) => {
  return (
    <button
      onClick={onClick}
      className={`btn ${className}`}
      type={type}
      disabled={isLoading || disabled}
      aria-busy={isLoading}
      style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
    >
      {isLoading && (
        <div className="spinner" style={{ marginRight: '8px' }}></div>
      )}
      {children}
    </button>
  );
};

export default LoadingButton;
