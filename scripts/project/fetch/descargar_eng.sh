# AI-assisted: codigo generado con IA (descarga de datos), revisado por David Vegas
set -e; mkdir -p ro_old; cd ro_old; A=https://assets.publishing.service.gov.uk/media
g(){ curl -sS --fail --retry 3 -o "$1" "$A/$2"; }
g RS_1213.xls 5a74ccf8ed915d3c7d5280fe/Revenue_Outturn_Summary__RS__data_2012-13_by_LA__Revised__-_18-Feb-2014.xls
g RS_1314.xls 5a75803440f0b6397f35eeb0/Revenue_Outturn_Summary__RS__data_2013-14_by_LA_-_Revised_28-Jan-2015.xls
g RS_1415.xls 5a7f6a5e40f0b6230268f5d1/Revenue_Outturn_Summary__RS__data_2014-15_by_LA_-_02-Feb-2016.xls
g RS_1516.xlsx 5a74bcfded915d4d83b5e8dc/RS_2015-16_data_by_LA_-_Revision.xlsx
g RS_1617.xlsx 5a82043ae5274a2e87dc0b55/RS_2016-17_data_by_LA.xlsx
g cor1213.xls 5a7c0e7fed915d41476227f2/LA_drop-down_capital_expenditure_receipts_and_financing_COR4_2012-13.xls
g cor1314.xls 5a808b69ed915d74e33fb096/LA_drop-down_capital_expenditure_receipts_and_financing_COR4_2013-14.xls
g cor1415.xls 5a7f3df8ed915d74e33f536c/LA_drop-down_capital_expenditure_receipts_and_financing_COR4_2014-15.xls
g cor1516.xls 5a7f5d02ed915d74e33f5f8b/LA_drop-down_capital_expenditure_receipts_and_financing_COR4_2015-16.xls
g cor1617.xlsx 5a81eb8a40f0b62305b91838/COR4_Total_capital_expenditure___receipts_Financing___Prudential_information.xlsx
g cor1718a1.xlsx 5f1aa2add3bf7f596b135aba/201803_COR_A1_REVISED.xlsx
g Capital_time_series_data_wide_24_03_26.csv 69c2a55b13f1436476e4436c/Capital_time_series_data_wide_24_03_26.csv
g cpr2.ods 6afc385c45d3e238322843f9/CPR2_2026-27.ods
g qru2.ods 6b0dbcfc091d49d03c56c2ab/QRU2_2026-27.ods
