import React from 'react';

/**
 * 下拉箭頭圖示
 */

interface ChevronDownIconProps {
    className?: string;
}

export const ChevronDownIcon: React.FC<ChevronDownIconProps> = ({ className }) => (
    <svg
        className={className}
        fill="none"
        stroke="currentColor"
        viewBox="0 0 24 24"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
    >
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 9l-7 7-7-7" />
    </svg>
)
