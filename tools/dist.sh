# 배포본 만들기: xdelta(무압축) + 검증 + 원본 폴더·G 드라이브 복사
set -e
cd "$(dirname "$0")/.."; O="../Jikkyou Powerful Pro Yakyuu 4 (Japan) (Rev 1).z64"; N=실황파워풀프로야구4_한글; G="/g/내 드라이브/실황파워풀프로야구4"
cp out/ko.z64 ../$N.z64; cp "$O" out/_o.z64
../xdelta.exe -e -f -0 -s out/_o.z64 out/ko.z64 out/_p.xdelta; ../xdelta.exe -d -f -s out/_o.z64 out/_p.xdelta out/_t.z64
cmp out/_t.z64 out/ko.z64; mv out/_p.xdelta ../$N.xdelta; rm out/_o.z64 out/_t.z64
mkdir -p "$G"; cp ../$N.z64 ../$N.xdelta "$G/"; ls -la "$G" ; md5sum ../$N.z64 "$G/$N.z64"
