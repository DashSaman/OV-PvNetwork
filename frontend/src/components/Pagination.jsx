import { useTranslation } from 'react-i18next';
import React from 'react';
import { FiChevronLeft, FiChevronRight } from 'react-icons/fi';
const Pagination = ({
  currentPage,
  totalPages,
  onPageChange
}) => {
  const { t, i18n } = useTranslation();
  const rtl = i18n.dir() === 'rtl';
  if (totalPages <= 1) {
    return null;
  }
  return <div className="pagination-container">
      <button type="button" aria-label={t('previousPage')} onClick={() => onPageChange(currentPage - 1)} disabled={currentPage === 1} className="pagination-btn">
        {rtl ? <FiChevronRight /> : <FiChevronLeft />}
      </button>
      <span className="pagination-info" aria-live="polite">{t('pageNumber', { page: currentPage, total: totalPages })}</span>
      <button type="button" aria-label={t('nextPage')} onClick={() => onPageChange(currentPage + 1)} disabled={currentPage === totalPages} className="pagination-btn">
        {rtl ? <FiChevronLeft /> : <FiChevronRight />}
      </button>
    </div>;
};
export default Pagination;
